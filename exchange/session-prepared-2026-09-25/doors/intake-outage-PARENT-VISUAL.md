# Parent visual witness — G-A14-f intake outage guidance

Recorded 2026-09-28 04:22:56 IST, source `6fffab7bac34c1d6e6ca00048e830e6dafb66699`, built index sha256 `daac9867cbe0856fea919dd0c32c73b2e5bf941a62afcbccedf4a20aa804c6e8`. Parent performed these observations independently of the maker using the Codex in-app browser. This is bounded visual/keyboard evidence, not the unit's code-review signature, actual provider-outage integration, complete accessibility floor or real-use permission.

## Fixture and boundary

The real built frontend was served on loopback. The first static-only preview had no backend and returned 404 for posture. For final-source checks, scratch `intake-preview.py` served the actual dist assets and explicit fictional posture responses at `/api/intake/safety-posture`; it never forwarded a request to any backend. Its local address was `http://127.0.0.1:56423/`. No report was submitted, no real data entered, no number called and no message sent. State controls lived only in scratch. True/false/posture failure here are supplied test responses, not observed provider states.

## Observed final-build cases

1. Explicit false: the extra member guidance section was absent; the permanent safety strip and emergency link remained. Browser DOM measurement returned viewport 320, content 320, emergencyLinks 1, textareaEnabled true.
2. Delayed false: scratch configuration set a 20-second response delay. Reload showed guidance immediately. Two actual Tab key presses moved focus from the permanent strip link to the prominent guidance link. After the delayed response had been served, the link remained focused and guidance remained visible. Read-only DOM observation returned focused `Is this an emergency?`, guidanceFocused true, guidanceVisible true. The next actual Tab moved focus to textarea id `content`; guidance then disappeared. This establishes the late-read focus interleaving in a real browser, with an explicitly delayed test response.
3. Explicit true: both standing and prominent guidance were visible, the textarea remained enabled, and viewport/content widths were both 320. Clicking the visible prominent emergency link reached `/emergency-help`; the actual page showed its emergency heading, 911, the fictional campus contact and return-to-report link. No call or form submission occurred.
4. Explicit local 404: a final reload kept guidance visible and the textarea enabled; viewport/content widths both measured 320. The displayed conditional words did not claim a known provider outage. The screenshot was saved after that final reload.

The browser's captured error/warning log query returned `[]` after the explicit true/false and emergency-navigation cases. This is only the available captured log for those cases; it is not a global console-error audit. The original pre-follow-up built layout was also inspected at the default IAB size; final screenshots listed below are the measured narrow layout. A temporary viewport override was reset; a subsequent measurement still reported 320, so no claim is made that reset restored the initial width. No operating-system display setting was changed.

## Images

Images are saved verbatim under `exchange/session-prepared-2026-09-25/visuals/` in the prepared evidence tree:

- `intake-outage-final-normal-320.png`: 25876 bytes; sha256 `da64e403e5edc77a230ea822622a824ac20997eae31652b5e30c362198750e3e`.
- `intake-outage-final-elevated-320.png`: 37905 bytes; sha256 `cc3eb7e5bcb8fad0f38e957a139c7bae2abdbda1089dba0b1025b04a37ef6a4f`.
- `intake-outage-final-emergency-320.png`: 34012 bytes; sha256 `4709d1561abecbb41b26cac8f6351e23dfd04616618c03c36687ed4a90de2139`.
- `intake-outage-final-unavailable.png`: 37905 bytes; sha256 `cc3eb7e5bcb8fad0f38e957a139c7bae2abdbda1089dba0b1025b04a37ef6a4f`.

## Limits and ownership

This does not test VoiceOver, NVDA, browser zoom, every responsive width, live backend breaker changes, actual emergency response, contact reachability, or the sender path. No screenshot or jsdom/axe result discharges the ratified human accessibility tasks. The independent unit door still owns source review and its own automated checks. Parent owns these browser observations; the maker may cite them only as parent-provided evidence. Token and dollar cost for these individual acts are unmeasured and included only in root cumulative accounting.

## Resource closure — 2026-09-28 04:39:41 IST

After independent door 4642 completed, the parent closed its temporary IAB tab; the browser tab inventory returned an empty list. Parent then identified and stopped only its loopback preview processes: PID 43198 (static assets on 56309) and PID 43465 (fictional posture fixture on 56423). An initial unprivileged process read was sandbox-denied; the approved read then found the Python executable path differed from the first identity predicate, so that self-guard stopped without killing anything. The corrected exact command/path check matched before SIGTERM. Subsequent listener queries returned no output and exit 1 for both ports. No automatic approval-review rejection occurred. Screenshots and source branches remain preserved; no worktree was archived.
