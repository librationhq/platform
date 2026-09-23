# Candidate05 — independent source disposition

2026-09-19. T0 off-cliff source review, prospective T2 transport correction. **Approved for a separately reviewed bounded local rehearsal with the exact inputs below.** This supersedes candidate04's execution refusal only for these corrected bytes. Candidate03 run01 remains failed and candidate04 remains preserved and refused. Nothing was imported, executed or edited other than this report.

| Artifact | SHA-256 |
| --- | --- |
| `candidate05/client.py` | `55395d75933eeb8dc652cbf3ba501b942b6a973fbf1926b08c59d5b40d125803` |
| `candidate02/provider.py` | `9eaba0c1b49948fd057eacef49c51a72b48d0348f2706d4e3b8586de4e21e108` |
| `tests/test_transport_observations_v3.py` | `0e4460f53054cf1e84ed1158dd445ca609160f8a1372d02753f4f6975f069361` |
| `PREPARATION-v5.json` | `568b705294003d94af2ce5db35bf2cb0a751cd3ca5d488818b369feed182af3c` |
| `candidate05/control-unwind.patch` | `71085eae9be026a64fa04b4563bafe38855839608a4fbd00ed3b7f081f5156ae` |
| `candidate05/README.md` | `e7ab95bec92ebd9cea0afe4efd987cc022ce26135bb0ae2bfcb7baf0696ace00` |

I authored none of this transport implementation or its tests. Read the complete candidate04→05 patch, final exception/finally path, rationale and preparation; independently rehashed all 38 preparation reference occurrences with no mismatch. AST comparison confirms only `stream_call` changes from candidate04. The ten-module selection changes only the client; provider and twenty v3 test IDs/bodies remain identical. Prior unchanged-source findings and limits are retained through `SOURCE-REVIEW.md` and `SOURCE-REVIEW-v4.md` (`1fc8028e990cb74f4e3a31110ac78130a6a3d1b24e5f6e659e5fcf418a37a197`).

The new final `except BaseException` follows both ordinary handlers, marks an actual control-exception unwind from the guarded body, and immediately re-raises. During that unwind, ordinary cleanup faults cannot synthesize a replacing `ProviderStreamError`. The explicit response close and unconditional connection cleanup still run; a new control exception raised by cleanup itself propagates. Ordinary primary transport errors still retain their primary facts plus closed secondary cleanup codes, and a cleanup-only ordinary failure on an otherwise normal return still fails the call. The local marker avoids incorrectly interpreting an exception currently handled by the caller as this call's own failure.

This corrects the concrete candidate04 counterexample: a body/callback `KeyboardInterrupt` followed by an ordinary response-close failure. It is a static control-flow assessment, not exhaustive runtime evidence for every asynchronous interruption during exception handling or cleanup. No signal simulator, return marker, callable replacement or new cleanup framework was introduced.

The genuine retained-traceback regression remains meaningful: four actual truncation cases across both protocols retain the true exception frame and assert response/file/socket closure without collecting garbage or closing product resources from the test. Eighteen other test bodies retain the previously qualified assertions; the unchanged external descriptor and thread checks must also pass. The cleanup-code value checks establish the fixed vocabulary, not runtime injection of every rare close failure.

No material source issue remains for this finite rehearsal. This verdict does not establish a successful run, external-provider/version guarantees, TLS/DNS, wire qualification authority, whole completion integration, durable late-safety processing, database recording or platform acceptance. A fresh reviewed instrument and actual saved cleanup result are still required.
