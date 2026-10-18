Saved verbatim by the accountable Codex hand at 2026-10-18T20:48:04.403909+05:30; original5548 report SHA256f5bacea8e26cf78e6f8a9e3addcb4056b4e335744f24eb8dc6ea6e1ced4792ff; save header is additional.

# 5548 — receipt streaming and causal-order source cure

**PRIVATE STATIC MAKER HANDBACK — UNREVIEWED; ALL TESTS UNRUN; NOT_READY.**
T2 off cliff. Own 5548 only. Started 2026-10-18 14:59:13 UTC, within the
registered 45-minute allocation. Root remains accountable integrator; this
maker has not independently accepted its own work or any predecessor package.
No source adoption, public act, runtime permission or real-use claim follows.

## What changed

1. `web/src/receiptGuidance.ts` replaces whole-body `response.text()` with a
   local streaming JSON reader shared by existing guidance GET and render
   acknowledgement POST. It counts each chunk's raw bytes before decoding,
   decodes UTF-8 incrementally with `fatal: true`, and checks decoded fragments
   before appending them to retained text. A reader is cancelled and released
   in `finally`; cancellation is also requested on abort. HTTP-error bodies
   and responses arriving after their timed-out fetch are cancelled unread.
   Decoder construction is inside the cleanup scope. No new framework or
   changes to the existing command wire were introduced.
2. The original **4096 JavaScript UTF-16 code-unit** decoded bound is preserved.
   The new raw ceiling is **12291 bytes = 3 × 4096 + 3**: valid UTF-8 requires
   at most three bytes per UTF-16 unit; an astral character needs four bytes
   for two units, and one optional leading UTF-8 BOM consumes three bytes
   without a decoded unit. This preserves valid multibyte/BOM text within the
   old decoded domain. Malformed UTF-8 now deliberately refuses rather than
   accepting replacement characters. This is a bound on this reader's admitted
   accumulation, not browser/network upstream allocation or a hard OS limit.
3. `test_receipt_guidance.py` now orders staging rows by the real `staging_seq`
   and asserts exactly `[deflection_sealed, contact_attempted]` in that order.
   Exact payload/actor fields, two-result count, both idempotent replies and
   every other Python test body remain. The entire 5545 known-report/card-ID
   refusal method is byte-identical, including its pre-connection 5 × 2 cases.
4. Eleven new frontend declarations specify eighteen planned cases. They cover
   decoded boundary/excess, multibyte/BOM preservation, field limits, raw-byte
   boundary/excess before decode, malformed/truncated UTF-8, reader cleanup,
   slow/late responses, and explicit-only acknowledgement retry for both
   report (`sealed/already_sealed`) and queue (`recorded/already_recorded`)
   responses. The original thirteen frontend tests remain unchanged apart
   from one added import outside their bodies. No test was run.
5. A prospective R209 registry append records PS121–124: inherited 4000ms
   request deadline; decoded/raw response limits; inherited nonempty 600-unit
   guidance fields; and inherited GET polling/backoff values. The exact
   **55141-byte 5540/5530 registry prefix is preserved**. These numbers are
   fictional, provisional and unmeasured. The append acknowledges the prior
   receipt-specific registration debt rather than backdating registration.
   Actual-main numbering, independent review and ceremony remain owed.

## Precise correction to predecessor history

5522/CHANGE-RECORD.md lines75–76 called `staging_seq` an invented fixture column
and replaced its ordering with literal/UUID ordering and count equality. That
explanation is false. Public migration0096 adds `staging_seq bigserial NOT NULL`
(lines95–96), while migration0127 explicitly requires the matching deflection
row's sequence to precede the contact-attempt sequence (lines341–344). The
staging UUID is not the relevant causal order. This report appends the correction;
no frozen 5522 history, source snapshot or refusal was rewritten.

The 5540 production helper presently stages the deflection before the contact
attempt on source inspection. This is not an executed positive result. The
restored test can distinguish the causal sequence while retaining exact payload
and count checks. GUARD-MAP.md specifies later positive qualification and an
isolated reversed-query-order sensitivity control, plus the stronger producer
mutant's distinct evidentiary requirements. No mutation or SQL was performed.

## What was preserved and what was actually checked

Ordinary file comparisons confirm that the complete guidance schema prefix
and the complete `watchGuidance` / `recordVisibleGuidance` function suffix are
byte-identical to 5540. Thus the exact route/privacy options, one-pending-attempt
identity, stale-result checks, warning/recovery states, hidden/offline behavior,
terminal/urgent stop, existing retry cadence, visibility checks and explicit-only
POST retry remain in their incumbent source. The transport still shares the
same **4000ms overall deadline** across fetch and body reading. Host timer
scheduling is nonpreemptive; no stronger resource/time guarantee is claimed.

Both actual consumers were read: React `ReceiptGuidance.tsx` and saved-HTML
`receipt-guidance-page.ts`. Neither is edited. Their existing form/contest
preservation and truthful recording controls remain covered by the old tests.
The report and queue server acknowledgement definitions were read directly;
no response type or route grant was inferred from a UI mock.

Nonexecuting Python AST parsing succeeded. It and textual comparison find only
`seals` and the ordered-ack assertion method changed among Python functions.
All twelve test names and their order remain; there are still 52 textual
`self.assert` call sites, with the one count-equality call deliberately changed
to ordered equality. All thirteen old frontend test bodies remain. New
parameterization yields eighteen additional planned cases, thirty-one frontend
cases total. These are source counts, **not runner results**. No TypeScript
parser/compiler was invoked, and no language/runtime compatibility is certified.

The new raw-ceiling pending fixture is deliberately not JSON: it isolates byte
admission before EOF, then the unchanged deadline. It does not claim successful
JSON at that raw ceiling. Complete valid multibyte JSON at the 4096-unit decoded
boundary, with and without BOM, is a separate pair of authored cases. The excess
case also checks that byte12292's crossing chunk never reaches the decoder.

## Chronology and exact candidate identity

Actual tests-first snapshot: **15:07:02 UTC**, while production source still
matched the base. Prospective settings were appended before the production
transport write at **15:07:47 UTC**. At **15:08:25 UTC**, the raw-excess test was
strengthened to observe that the crossing chunk never reaches TextDecoder;
this is disclosed as after initial implementation. At **15:09:24 UTC**, decoder
construction moved inside `try/finally` to cover its own failure cleanup.
Original tests-first bytes and both refinement records are preserved.

| Candidate path | Bytes | SHA256 |
|---|---:|---|
| web/src/receiptGuidance.ts | 11007 | e59eb1fdafb737c5acdfd454cdc0615047905d0d5c800e6a21aec6160c34a3f0 |
| web/src/ReceiptGuidance.test.tsx | 24033 | b943e02695f13cb1a02250b5f2e577a34b71a21c1220c0e5c82f5038fbed7db2 |
| packages/spine/tests/test_receipt_guidance.py | 11839 | f4221483143dcc87d505978ba60de3c5d322761ea98d3be0c1e5dfbde30bbe8f |
| exchange/PROVISIONAL_SETTINGS.md | 58316 | 8800179d9855fd836f6bc540d116abb1fedf48241cfdc9fb2e115ba2f623abb5 |

SOURCE-BASES.json names the exact source of each base; SOURCE-MANIFEST.json
pins each replacement. The Python base is specifically the 5545 successor
f96aad21284475613fe2e612f27b443b892f398eb70a65a89c20f086d35f0c42.
The other inputs match 5540 manifest
65b669f60c5a6b89ed59319cfd81bff3734fbd19cac5208b76403f20be18beb7.

The declared public basis is local `7d9185acef112b0da5b3123350f9de6e9428066c`,
not a remote freshness claim. Read-only Git blob hashes for migrations0096,
0127 and the R209 ruling file matched the corresponding file bytes read.
Card marker-exclusive bytes3212 hash
`e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`;
Vision file hash
`512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.
READ-PROVENANCE.json separates actual semantic read scope from whole-file hashes.

## Remaining obligations and explicit stop

This is a proposed cure for 5543 F2/F3, **not closure of that refusal**. Different
ordinary and bypass reviewers must judge the exact frozen files. Root's separate
app/journey work owns F1/F4 and the access boundary; this package changes neither
app routes nor journey census. All frozen predecessors and their refusals remain.

Every test, compiler, build, browser/native, database/SQL, integrated acceptance
and mutation sensitivity run remains **UNRUN**. Actual browser cleanup/layout,
load adequacy, ordered staging and recovery semantics still require qualified
runtime evidence after the applicable holds are lifted. Existing runtime STOPs,
5214 round4 NOT_READY, the complete landing ceremony, disclosure boundaries and
all human/real-use qualifications remain. No target imports/evaluation, scanner,
service request, host/process probe, provider/network, install, spend, account or
host change, commit, push, publication or merge occurred. No subdelegation.

**Next action is root's accountable integration and different-agent cure review.
This maker stops at this frozen source handback; nothing is automatically armed
for runtime or publication.**
