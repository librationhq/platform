# Independent Holds v3 recheck — 15 September 2026

**ACCEPT for the bounded cancellation-ownership cure, on the exact composition below.** No remaining material defect was established in this recheck. This is T0/off-cliff exchange evidence, not implementation enactment, full R6 qualification, landing permission or a door review. I authored none of the candidate bytes.

The v1 and v2 refusals remain intact. The controlling v2 report is `../.. /v2/reviewer-one/independent-review.md` (path intended relative to the Holds packet root: `v2/reviewer-one/independent-review.md`), SHA `670c19459ed3aefd3a86a10e69cbc0cbe42066982d8d4da55b6467a6bd0abeed`. Its two cancellation failures are cured on these bytes; that does not retrospectively approve v2.

## Exact subject and reconstruction

Paths below are relative to `exchange/r6-holds-client-2026-09-14/v3/` unless stated otherwise.

| Subject | SHA-256 |
|---|---|
| README.md | e7b9b8a0342ebf760c075cec2be0a55f55dd29282a988781ab4aba4875cfa492 |
| source-manifest.json | 621120b65227df8a10b6b5bb273d086753f6169671e318031c32f2d774823d7f |
| ownership-only.patch | 80c29792e3dbe0653de382b8f31ef9691c233fd3df064c691f1d9f13a8f553a6 |
| candidate.patch | 4faffd83229e77518ed843c3df4685f3035cf25f7c96ae5dd43ae4cd8b26e092 |
| candidate/web/src/console/Holds.tsx | 7d353a74b756226545df90da54159aa9e0b9a9ddec0d4c1704877ca92837fe2b |
| PROVENANCE-CORRECTION.md | c5fa846c5fb13059aab7b53d5927e381ee28fc7671b33377163cd62aae6eef0f |

Independently checked all 50 candidate files and 48 predecessor files. The narrow patch reproduces every final hash with zero fuzz/offset. Cumulative reverse application reproduces every original hash/absence recorded in the manifest, and forward application returns every final hash. This checks the declared finite original identities, not a broad current-product inventory. All 50 source hashes were checked again after execution.

Only Holds runtime and two new test files differ from v2. ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`, holdsReview `a8c36f922ab3ae86ee6ee4982d9ca89a823c13fca117d0285b9a399b51999e4a`, actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`, consoleSession `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`, and CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` remain unchanged. The composition also retains session-v2 Shell `fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c` and CampusSends `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0`. Those dependencies retain their prior bounded provenance; this is not a new wholesale review of them.

## Findings and actual checks

Holds.tsx:278–301 gives each editor preparation a serial that expires on cancellation, newer opening, revision/ready transition and unmount. It does not regain validity when a draft returns A→B→A. Lines378–394 require ownership before dispatch and on both sides of body decoding before recovery mutation. A current-origin401 still reaches revocation at line385 before this preparation fence; old session/card/identity visits remain excluded by current(). The final-request body and reconciliation at396–418 are unchanged.

**35 selected cases passed; strict TypeScript exited0 with no diagnostics.** Existing Node22.23.2/Vitest4.1.10/jsdom and dependencies only:

- My exact strongest v2 cancellation probe was copied byte-identically (`75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735`): headers and JSON decoding begin before cancellation, then an enabled newer review exists before old409/malformed200/valid200 completes. All3 pass, including both prior failures.
- Ten new independent lifetime cases pass: draft and identity A→B→A before/after decoding; full component replacement under identical identity; current cancelled401 redaction with owned/outside focus; old401 under a newer generation; late malformed decoded preparation while a newer final is pending, then unknown, then reread/readmission. No automatic final retry or loss of the neutral prior-attempt latch was observed.
- Five byte-identical prior controls pass: two target-removal/outside-focus cases and three explicit recovery/read-order/raw-draft/unknown-sibling cases.
- The17 newly maintained ownership cases pass, covering all three actions' cancelled404/409/malformed200 and related lifetime controls. I inspected these test additions; no existing expectation changed.

The first runner launch used the wrong relative working path for config/probe creation, then stopped for missing config before any tests ran. That harness-only failure is preserved in `harness-start-failure.txt`; corrected paths produced the above results. No product assertion failed in the v3 executions.

The frozen README/manifest originally conflated two revisions of my cancellation probe. The appended provenance correction accurately identifies the earlier whole-response-delay source actually executed by the maker and the later headers-before-cancellation source I independently executed here. Maker138 is not evidence for the later probe. This correction is necessary when reading the unchanged frozen claims, and supplies no additional runtime proof.

## Copy and limits

No visible wording changed in v3. V2's reviewed/proposed temporal labels and reload instructions remain routine factual D10 classifications on their exact strings. The four action-consequence paragraphs and initial authority/guard enactment remain founder-reserved; this approval grants neither.

This is DOM/mock evidence, including local admission focus with a callback spy; it does not newly qualify arbitrary parent focus handling or borrow root's browser/API results. No served model, native browser, API, PostgreSQL, full oracle or wholesale138/705 run occurred. Full navigation/remount reconciliation, historical outer-review proof, R3 handoff, complete-platform terminal enforcement and reserved enactment remain owed. Component-remount callback isolation here is not durable final-outcome reconciliation. Existing explicit operator-recovery/login focus limits remain outside this cure.

`source-verification.json` SHA `04e570b6f52c7c863bbb276172128531c1bfeb4e6bc6f662709145d8e4133c87`; independent18 log `bb6937faf0c971e64ae9ea8d3f9a2e09c250231a636cabb90c0ebb147ffdcecb`; maintained17 log `932d091e505733a8c727fd650607e3b4e1473b7b97e916a376a39e06e29744d4`; new probe `43cc9657d5e2a30a968491223ea3b38cc24e3088dcb45815b8d51070f2440400`; `verification.json` SHA `2d7e877fdc0ce81fce57fdea89d2cc381ba5eb27c5116e0cc4224edb3ef4ec92` records commands' configurations, evidence hashes and scope. Empty `types.txt` SHA `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

Recorded stop: the bounded recheck is complete. No product changes or additional execution are armed.

Path precision: the predecessor report's exact repository-relative path is `exchange/r6-holds-client-2026-09-14/v2/reviewer-one/independent-review.md`; the spaced shorthand earlier in this report is not a filesystem path.

Reproduction commands: from `v3/reviewer-one`, use the named Node binary with `node_modules/vitest/vitest.mjs run --config vitest.config.mjs --configLoader runner --reporter verbose` for the18 independent cases and the same command with `--config maker.config.mjs` for the17 maintained cases. From `reviewer-one/candidate/web`, use that Node binary with `node_modules/typescript/bin/tsc --noEmit --pretty false`. These finite commands are complete; no broader suite was run.
