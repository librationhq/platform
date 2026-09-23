# Independent own-record backend source review

Reviewer: `/root/member_binding_review_one`; nonauthor of the candidate. T0, off-cliff, exchange-only preparation. This review executed no application, test, API or database code and changed no implementation.

## Finding: P2 — cursor timestamp normalization can escape rejection handling

In the exact candidate `files/packages/spine/api/member_record.py`, `_time` at lines 51–57 accepts an aware ISO datetime and normalizes it with `astimezone(timezone.utc)`. `_cursor` at lines 60–85 catches several parsing exceptions but not `OverflowError`; neither does the route's error handling at lines 268–273.

A current member can construct a cursor with matching scope, ordinary valid cutoff and UUID position, but `after_at="0001-01-01T00:00:00+01:00"`. UTC normalization requires a year outside Python datetime's range. The upper-bound counterpart is `9999-12-31T23:59:59-01:00`. The source therefore predicts an uncaught `OverflowError` before the intended `CursorRejected` response. This is a source-derived expected failure, **not an observed HTTP 500 or a runtime reproduction**.

The falsifiable consequence is failure of the promised bounded malformed-cursor 409 path; the handler also cannot establish its every-response cache-header behavior for that escape. This finding does not establish disclosure or broader record ownership. Catch the normalization overflow as an invalid cursor and add finite regressions for both bounds, observing status and cache headers through the actual endpoint. This is an ordinary engineering cure, not a founder decision.

## Supported source properties

- Authentication uses the current member cookie inside the owned tenant transaction. Tenant selection is server-owned, and no operator fallback grants member ownership. Unknown/duplicate query keys are rejected. The exact cursor keys bind tenant, member, session and view kind; its unsigned navigation positions do not override SQL ownership predicates.
- Report selection requires the current member's authenticated direct member-web provenance, matching receipt/source/origin lineage, retained same-member submission-session evidence and `comparison_available`. The submitting session need not remain active for historical ownership. Raw narrative, contact details, internal provenance and unrestricted disposition reasons are not projected. The latest supported human disposition is read against the immutable origin card.
- The notice path remains restricted to the synthetic tenant and synthetic-local identity mapping. Guidance is selected from approved signed words with hash, frozen-content, card, snapshot and signed-audience checks; correction provenance is separately checked. Unsupported evidence yields unavailable rather than speculative text. Delivery metadata is allowlisted. No real identity-to-delivery mapping is established by this preparation.
- A successful page is serialized before its `access.member_view` staging insert, and the response is returned only after the transaction context commits. The staged audit identifies the member and exact returned record references, including an empty page. Insert and commit failures are intended to return a sanitized failure. Durable staging is not a claim that sealing is complete.
- Keyset pages are bounded to 20 entries using a 21st entry as continuation evidence. The cutoff bounds entry timestamps; `read_started_at` marks the start of the read. These fields do not claim a simultaneous historical snapshot across READ COMMITTED statements or pages. Current status and session checks retain their stated live-read limits.

These statements describe the selected source and its intended constraints, not executed integration results. In particular, current-session revocation is not serialized through response commit, and the source does not claim that stronger boundary.

## Inputs and verification

Read `SCOPE.md`, backend README, the selected manifest/check record, all three candidate Python files and SQL fixture, and the applicable named reused source. The diff output itself exceeded display limits; each of its four added-file sections was instead mechanically reconstructed and compared exactly with its corresponding current file. All four matched. No peer review was read.

Independent source-only checks: 14 direct dependency hash matches; three candidate Python AST parses/hash matches; 14 prepared selected test methods (13 base methods plus one additive correction method), exactly matching the recorded selection. **Executed tests: zero. Executed SQL: none.**

| Input | SHA-256 |
| --- | --- |
| API candidate | `e928442a710225abe67b9c2d7b319c2cd3de2f3526874bf50cbfd723dcf31ba5` |
| Base tests | `0b5c9b959736cd38e6284cbd7e35d1338cce79eba5668832adb331267a14c24d` |
| Correction test | `32d4522cf0010ae307dca69f48ab0ff2126ff65ca1710617e01cbcd6ede25bbf` |
| SQL fixture | `9cb1cc94ef29013996ecfe13eb9e39f592aaf9392b0950933d02a586168ddd59` |
| `sources.json` | `2554d245c78686543f8218fb49ea905708c8651001a32047251451f6a7c01ce3` |
| `source-checks-v2.json` | `309b30ec9371a2b482edfdd7017cd2b26ec7a7a59900829bb596b87cf8b9adcd` |
| `implementation-v2.diff` | `1f0498e174cb91705feefa7988a7d1c722cd2d26a756187a5233395e7bce8530` |
| Reviewer `EVIDENCE.json` | `83dac27d900fdad46f55c52430c4f6be123890e39c343f0ed96784e11146d8df` |

The accompanying evidence includes every direct dependency path/hash, packet documentation hashes and the exact comparison results.

## Limits and disposition

Runtime grants/RLS, the complete endpoint-to-receipt-to-read join, transaction failure behavior, the synthetic notice fixture, and all 14 prepared methods remain unexecuted. Router insertion in the test app does not qualify actual assembled app or built-SPA route ordering. Qualified redaction, other disposition routes, post-retirement ownership, real identity ingestion, inbox delivery, appeals and departed-member access are outside this completed source review. Existing ground/quarantine/normalizer paths have not been reopened or newly qualified.

The candidate should receive the bounded cursor cure and an actual discriminating test before approval. This is a source-review refusal, not a runtime or landing verdict.

REFUSED
