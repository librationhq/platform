# V3 probe provenance correction

2026-09-15. This appended correction qualifies the frozen README's statement that the independent probe was copied byte-for-byte and the frozen source manifest's `independent_probe` entry. The files, manifest, README, runtime and recorded test outputs remain unchanged.

| Artifact | Exact SHA-256 | Meaning |
| --- | --- | --- |
| `v3/probes/cancelled-preparation.test.tsx` | `af857012c38e298315efcc8b5ffde5b98e464c667e0679de8689a01eb365a31f` | Earlier reviewer source preserved by the maker. It delays the complete old response until after cancellation and the newer review. |
| `v3/candidate/web/src/console/CancelledPreparationProbe.test.tsx` | `9cd6dba0a6e951f8eadc14a4cc29be34d52e0eac12eedc370ca8e453ec98fb7d` | Executed adaptation of the earlier preserved source, changing only its three relative module imports. Assertions and test logic are unchanged from that earlier source. |
| `v2/reviewer-one/probes/cancelled-preparation.test.tsx` | `75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735` | Later independently strengthened reviewer source. Headers arrive before cancellation; decoding the old response body remains pending until after the newer review. |

Paths in this table are relative to `exchange/r6-holds-client-2026-09-14/`. Both probe revisions were read and their hashes checked for this correction.

The manifest's `original_sha256` identifies the later contents measured at its named reviewer source path during manifest generation; it does **not** identify the revision copied or executed for the maker's V3 runs. Its `preserved_copy_sha256` identifies the earlier exact revision actually preserved. The `execution_adaptation` statement applies to that preserved `af857012…` revision and its executed `9cd6dba0…` adaptation, not to the later `75e76a00…` revision. The README's byte-for-byte description must be read with this revision distinction.

The recorded independent-probe red result (two failures, one pass), green result (three passes), and its three cases within the final 138-case run used the earlier source's executed adaptation. Those runs are not evidence of executing the later strengthened body-delay probe. Any independent execution of that later probe requires its own evidence. This correction makes no new runtime, test-result, or approval claim; no tests were rerun solely for this attribution correction.
