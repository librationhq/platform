*Saved verbatim by the orchestrating hand from worker 4943's fourth SubagentHandback message, round 4 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:14 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `6a1e541e5` over `8b2f31ff1`, tree clean, numstat app +6/−2 and test_api +4/−1, the test's only change the longer pinned sentence (stricter), not pushed.*

MAKER 4943, round 4: the clause is added to the reply contract and committed locally as `6a1e541e5`, on top of `8b2f31ff1`. Not pushed. The pinned test went red against the old copy and green against the new.

**Numstat:** `packages/spine/api/app.py` +6/−2; `packages/spine/tests/test_api.py` +4/−1.

**The sentence, whole** (identical in `SMS_REPLY_CONTRACT`, the route docstring and the test's pinned copy): "The outbound seam sends the reply of every answer that carries one, 2xx or 503: a 503 whose reply does not reach the wire drops the standing 911 line, so the wire gate's acceptance must check that the adapter sends it. The provider must receive a 2xx that carries the reply, or the reply goes out through the provider's send API; this route's status is for the seam, never for the provider."

**Red** (new test copy, old product copy), line 553: `AssertionError: "…for the seam, never for the provider." not found in "Nothing was saved. The outbound seam … that the adapter sends it."`. `FAILED (failures=1)`.

**Green:** `test_api` whole, `Ran 29 tests in 41.481s` / `OK`. The architecture map check is still byte-equal.

**AST:** no assertion call changed: 122 before, 122 after, 0 changed. The only test literal that changed is the string assigned to `contract`, which both `assertIn` calls in the OpenAPI test read. Before, it ended "…that the adapter sends it."; after, it adds the provider clause above.

Working tree clean (0 lines); container count for 4943 is 0.

**Revert:** `git revert 6a1e541e5`.

6a1e541e58bc165cb091e0318471440d4d255417
