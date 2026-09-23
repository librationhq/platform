# Independent reviewer two — notice client v4 recheck

2026-09-14. T0/off-cliff, report-only. I authored none of this candidate. I inspected the exact v3-to-v4 delta, shared dependency use, status ownership and Python-reason derivation. I independently reran my seven original functional probes without changing their source and wrote the successor checks described below. **No material refusal remains in the bounded v4 subject reviewed here.** This is not an oracle, door identity, enacted amendment, landing authorization or full R6 acceptance.

My v3 refusal remains unchanged at `../../reviewer-two/independent-review-v3.md`, SHA-256 `f6567af84d646966185b73198fd0546fad55b838f53f0f7a1e9a510c4f1d314d`. The original observational retry follow-up also remains unchanged at SHA-256 `9cd061fe07b4f116d6d2ab60c91307c7d57b3f21973b9d2d389b4d375a5017ca`. It deliberately waits for v3's false refusal text and remains a valid historical defect demonstration; I did not relabel it as a passing unchanged v4 oracle.

## Exact subject and reconstruction

| Artifact | SHA-256 |
|---|---|
| Seven-file cumulative `candidate.patch` | `953533e663481f4ed5dabb1e106c3904f0e404e8971a8f7b604d17136f944253` |
| Five-file `notice-v4-only.patch` | `b0de24db03ccee6002d12141551843691dbedf158dbb9f23e00950460ed72d45` |
| `source-manifest.json` | `83164a38b121e60ba8abe07aeb60fcaf7ee2c64a172fec168589c3729f6671aa` |
| `CaseRoom.tsx` | `c5ad566e2d50122c5d18e53456beb5e09b398c148d2d686f56f4fdd442adf7ec` |
| `noticeReview.ts` | `c0c6e0b189fdba997d7e5eaa7c657c15f5977478f1803c4cebc3b05f1c954062` |
| Required external `actionResponse.ts` | `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d` |
| Required external `ReviewConfirm.tsx` | `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` |
| Required external CSS | `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` |
| Server contract | `5923e76ac86573b0406e129a729d590a5e58f208d00104f1c7532b911878204d` |
| Server cumulative patch basis | `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827` |
| D10 composition dependency | `961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a` |

I independently reconstructed the cumulative patch from the named actual originals and the narrow patch from my frozen v3 reconstruction. Both matched all seven candidate source digests. All seven listed dependency artifacts matched their named hashes; unchanged supporting source copies matched the actual originals. These checks used `/usr/bin/patch` only in reviewer-owned directories, with no Git or product mutation. `source-verification.json` records the complete measured map, SHA-256 `fd9698e3061da3f5e9232bbdb528df7f7e0262bb4ddc2db4b44dcef04dc4be7b`.

## Disposition of the failures

**F1 — malformed final errors: cured for the tested boundary.** The notice final caller retains its own 401/404/409/422 allowlist and now calls the unchanged, separately independently reviewed `isActionRefusal(status, body)`. Wrong-status arrays and malformed/empty 422 arrays therefore remain unknown rather than releasing the notice-level competing-intent latch. The public-read/preparation explanation helper is now visibly separate and accepts textual explanations only; it supplies no final-outcome authority. Current 401 redaction still occurs immediately before body parsing.

My original malformed409-empty-array and malformed422-mixed-array probes both pass unchanged. Two independently authored successor tests wait for truthful UNKNOWN, then drive **Back to edit** or **Cancel review**, attempt both notice openers, reread an empty list, and reread the same draft again. Exactly one preparation and one final request remain; both intents stay unavailable; the disappearing row never establishes completion or a false empty-card claim. These successors retain the substantive one-final assertion while replacing the historical follow-up's deliberately false expected text.

**F2 — contradictory recorded reason: cured for the tested and source-inspected relation.** The parser requires exact equality between the returned recorded reason and Python's stripping of the raw reason within the existing plain-line alphabet. The source uses an explicit 17-character edge set, not JavaScript `trim()` or broad `\s`, checks raw and recorded reasons against the existing validity rule, and changes no submitted raw bytes. BOM and other non-stripped characters are retained, including their ability to stop removal of spaces behind them. Internal spaces are not collapsed. There is no new normalization policy or server change.

The original unrelated-recorded-reason probe passes unchanged: the client shows the invalid-review message and offers no final refusal control. I independently derived additional expectations with Python **3.12.14 / Unicode 15.0.0**, reading only the current public `_CONTROL` regex from `console_api.py`, then using Python's actual `isspace()` and `str.strip()`. I generated **387 inputs**: all 17×17 admitted leading/trailing-space pairs; 17 paired-edge cases with BOM barriers and internal spaces; five retained BOM/Mongolian-vowel-separator/zero-width-space/joiner/word-joiner cases; and all 76 forbidden controls. The v4 predicate matched every expected admissibility/relation. Every admitted review preserved its exact raw string in `finalBody`; changing its recorded result was refused. This is an independent expectation generator, not a replay of the maker's 115 fixtures.

**Late definite refusal after row remount: independently checked.** The attempt now records its originating row generation. The local action owns a refusal while still mounted; a parent status renders it after generation remount while the row permits a fresh review. Its focus request is consumed on the committed result render instead of remaining armed for a later unrelated read. In my separate approval and refusal cases, a pending final survived Reload case returning the same draft; its later proper409 then produced exactly one named notice/actor status, focused that status, and allowed a fresh draft reason. A subsequent reread after focusing an independent recovery input did not steal focus or duplicate the retained refusal. This finding was originally raised elsewhere; the described v4 observations are my own execution and do not import that other reviewer's verdict.

## Actual independent execution

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-notice-client-2026-09-14/v4/reviewer-two/runtime/vitest.config.mjs --configLoader runner
```

**12/12 tests passed**, two files, Vitest 4.1.10, reported duration 1.23 s:

- Seven byte-identical original functional probes: the three earlier failures plus proper409 recovery, old success/401 under a same-UUID renamed actor, and current401 redaction before a delayed body without later recovery-focus theft.
- Two successor no-repeat tests for Back/Cancel plus absent/returned public rereads.
- Two late approval/refusal409 remount status/focus cases.
- One relation test iterating the 387 independently Python-derived inputs. The 387 inputs are not counted as 387 test cases.

No maker suite or copied-maker re-execution is claimed as my work. The reported 182-suite and 17-copied-probe passes and the root's browser/API composition remain separately scoped evidence. These independent tests use existing Node22/local dependencies, jsdom and fictional fetch envelopes. They make no live API, database, provider or browser/assistive-technology claim.

| Reviewer evidence | SHA-256 |
|---|---|
| Original unchanged `reviewer-two.test.tsx` | `159262b35711c62ca469d8b1e578a19e23edf6629131f9d62b4bc82adec706e6` |
| New `reviewer-two-successor.test.tsx` | `c6f2c64dc526a5f06459d66ca1075039cbb18462bb6a40886d8043475daa2366` |
| `probe-results-v4.txt` | `2fb7fa7cd08a8dfafb460f895ed9793d7df85e1192c850e33c5056fefd7aa360` |
| `derive-python-cases.py` | `05efdeb6dcbfed87bf0157a6a26dc5b0ba200d4516101e1ca6b37845cd836557` |
| `python-derivation.txt` | `0a498b661479eb7ff6ca719cd3cf193df16f89c9f19aac5a2a57a727f99a071b` |
| Generated `reviewer-python-cases.json` | `452ec004a5452c1a6856e3c3c70c62bb0b64f0361c532dc473a31e094f4d5e40` |
| `prepare-runtime.py` | `b72e35179794713ef9d53e0e91ba03ed390f655787ec799481768bd13fe72589` |

## Copy and scope

The narrow source diff introduces no new user-visible sentences. My v3 report's exact-copy classifications remain their historical record: Q6 labels and W1–W3/W5/W6 come from the approved wording; ordinary typed labels, attribution, loading/recovery and implementation limits remain routine under the selected D10 boundary; inherited refusal/approval consequences retain their reserved meaning and are scoped to this notice act. This cure fixes the conditions under which existing wording can be truthfully shown. In particular, malformed errors no longer receive the definite-refusal fallback, and “Reason to be recorded” no longer accepts a contradictory reason. There is no new founder authorship, privacy guarantee, audience entitlement, safety instruction or normalized-reason policy.

All prior explicit limits remain: this CaseRoom ledger lasts only while its parent is mounted; full-page navigation, shell unmount/reload and durable outcome reconciliation remain unfinished. The outer server commitment is a transient precondition, not retained historical proof of the whole review. The existing nine-field safe audience view, server artifact binding and narrowly validated receipts are unchanged; approval still does not establish delivery or a folded chain seal. Whole ConsoleShell identity flow, complete real-browser/API/AT qualification, full oracle, separate adversarial pass, reserved enactment and landing are not established by this report.

All writes remained in this reviewer directory. No product/canon, Git/index/refs/remotes, protected scanner, vault, parked package, service, secret, provider or real data was changed or advanced. The v3 refusal is preserved; this bounded favorable verdict applies only to the exact v4 hashes and dependencies above.

**Bounded verdict: SAFE TO LAND**
