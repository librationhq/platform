# Independent fixture-order successor review

2026-09-19 · retention_schedule_review · T0/off-cliff, source-only review of the F-010 test correction. I authored neither this suite, its successor, the four product candidates nor its launcher. No target import, SQL, test or service execution occurred.

**No material defect found in the narrow correction. Ready for a separately bound successor execution instrument; this is not a passing runtime result or a landing approval.** The original failed run and source remain preserved.

I read the saved `rehearsal/OUTCOME-run01.md`, original independent `SOURCE-REVIEW.md`, exact patch, both versions of the changed method, and the actual `ready_human`, `fold_actual`, `raw`, structural `publish`, refusal/state and selection helpers. The first run reached fourteen methods but left the whitespace-only actor refusal untested: its second setup encountered a nonzero quarantine count. The recorded failure does not itself capture the underlying SQL exception. The source explanation is sound: structural publication inserts `max(events.seq)+1` and marks that raw source folded, without moving `chain_state`; the real publisher obtains its next sequence from `head_seq+1`. It does not reselect the already folded malformed row.

The successor builds both genuine cards before either adverse structural publication. Its two real setup folds therefore precede any deliberately non-chain event. It then retains both actors verbatim (`system_job/fictional-machine` and `human/three spaces`), the same raw source and exact structural publication helper, and the same named-human refusal plus unchanged-state assertion. There is no real fold after either malformed insertion in this method. No chain-head repair, fabricated successful publication, dropped subcase, weakened quarantine check or product change is introduced. Structural adverse metadata remains distinct from a valid publisher-produced chain.

AST comparison identifies exactly one changed function: `test_invalid_latest_published_human_never_exposes_older_or_machine_choice`. All other function ASTs are identical. The fourteen ordered method names/IDs and strict `load_tests` inventory are unchanged. Comparing manifests shows only the test module binding changed in the 65-module map; the four product candidates and eleven empty initializers are unchanged. All 138 ordered SQL inputs are identical. I rehashed 222 manifest reference occurrences (220 distinct paths), with no byte-length or digest discrepancy. Existing source review is reused for unchanged product/fixture behavior, not silently replaced by a new whole-stack audit.

| Artifact | SHA-256 |
| --- | --- |
| `test_verification_basis_v2.py` | `28a33dd8354e105bf5470aabc0f9b94c1e7a414fb8596fa431e6da42f21b0353` |
| `PREPARATION-v2.json` | `d7e2c3760850c7a4e8c609413a139670bd3504a3165d1eb4291476e89833408b` |
| `fixture-order-v2.patch` | `20a151d37174dd4b100d3cbeb0965749af738e8a03b051861567d71261c97a55` |

Actual rerun must still reach both adverse actor assertions and pass all fourteen methods with the exact selected subjects and runtime, observed schedules, role boundaries and complete cleanup. No full heartbeat, provider, HTTP authority, production coverage, retention activation or platform acceptance follows from this finite source review.
