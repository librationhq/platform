# Review-opening successor instrument readiness

2026-09-19 · retention_schedule_review · T0/off-cliff static delta review.

**READY for one root-owned run04 using these exact bytes, after root reads this report and the separate schema source review.** No target import, test, SQL, Docker or network action occurred here. I authored the previously selected intake app, not this launcher/schema fragment; independent approval of that unchanged app remains runtime_preflight_review's source and v4 instrument reviews. This review is independent of the new schema/launcher delta, not new self-approval of the app.

| Exact successor | SHA-256 |
| --- | --- |
| `run_db-v5.py` | `f218294d0b4998e2e50f77f5a5a40220d6d3b9d83d93ad336eeb67a6e092971f` |
| `SELECTION-v5.json` | `bcdfdd99d8911ba47b474d50fd8cce2be822b04b1a8ccce54e037560bcb16c72` |
| `review-opening-v5.patch` | `00a1ef890f2eed14367f54f6b4b4bcb112fff9aea3b63cc6d8a19f1b658de7be` |

The saved patch equals the complete v4-to-v5 launcher difference. Only `bindings` changes among function/class ASTs; the other changes are the run04 output, selection filename and SHA. Loader, child, network/listener rules, runtime/native/public-CA observations, parent reuse and cleanup code are unchanged. `run04/` is absent at review; earlier inputs and RED outcomes remain preserved.

The changed binding code first reconstructs and checks the original 137-input count and digest. It then inserts exactly the disclosed fragment before the fixture and requires 138 inputs plus ordered digest `8fe50cc3991b6d3ed266f65885996e3378bdbacfbf26f3f4386d4b7623f0b3d0`. The existing expected-count and scope metadata are coherently updated to 138. Every resulting SQL entry is hashed before use and joins the final drift inventory; the fragment is not an unbound late append.

I independently materialized the selection without executing target code. The old 137 entries equal actual run03's complete ordered path/hash list. The new 138-entry list differs only by the reviewed fragment at position 137, with the unchanged fixture last. All 94 module entries equal actual run03, including fifteen empty initializers; their digest remains `c9aa772220bd464bb594f72019e1f3186294d3ae24d97e5475aae92f7753dc67`. All eighteen exact IDs and the test bytes are unchanged. I rehashed 294 reference occurrences (287 distinct paths) across the materialized manifests, modules, SQL and review inputs without discrepancy.

The separate schema review is `../living-loop-tests/review-opening-schema/SOURCE-REVIEW.md`, SHA `08593713cea8673dc9e00d403825ef90811555512087baf07591b3d952f4b532`. It is this review's explicit prerequisite, not recursively inserted into the already frozen selection. The fragment reproduces the original review-opening DDL except its disclosed conflicting registry INSERT; no new numbered migration, grant, RLS or trigger change is admitted. The actual numbered `0125` dependency and mixed-schema limitations remain as that report states.

The established run limits survive: loopback database 9856, exact cached owned image, registered fictional provider endpoints only, qualified runtime and external runner SHA, 150-second child/360-second parent work bounds plus finite cleanup, owned container identity/removal, no surviving added threads/listeners and final drift/cache checks. Host-system/CA trust limits and Python-audit-versus-native-libpq limits are unchanged. Dispatch retains the passing runtime-parent prerequisite `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`.

Actual execution must still pass all eighteen strict methods and retain truthful observations/cleanup. A passing run would not alone qualify review-opening export secrecy, every length/immutability control, the full approval ceremony, static UI, real providers, canonical migration order, activation or platform completion. No landing or separate adversarial-pass verdict follows.
