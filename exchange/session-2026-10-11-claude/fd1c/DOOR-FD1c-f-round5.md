*Saved verbatim by the orchestrating hand from worker 4942's fifth SubagentHandback message, round 5 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:41 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4942, round 5: bypass door for the module-wide `setUp` at `725724341`

The module-wide `setUp` changes no base test, hides no case any test used to catch, and the maker's claims hold where I measured them.

**How I tested:** the tip is `725724341d552216cee82083384b4cffb44880e0`, with 0 porcelain lines before and after. I ran with `python3 -P` and `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4942`, one module per call. Scratch is deleted. Container count for 4942: `0`.

## 64(b)
**1. Every check.** My definition: each `self.assert*` or `self.fail` call site in `NativeFrontDoor`, counted by AST.

| commit | tests | checks in tests | checks in all methods | `_admitting` calls | `setUp` |
|---|---|---|---|---|---|
| `410cb41a0` | 16 | 126 | 133 | 0 | no |
| `e6606a2b3` | 25 | 211 | 227 | 8 | no |
| `725724341` | 25 | 211 | 227 | 0 | yes |

- **Against `410cb41a0`:** base methods changed `[]`, removed `[]`. Base statements changed: 0.
- **Against `e6606a2b3`:** six tests lost their wrapper, the legacy test among them. Each keeps its checks, with the same multiset (`True` for every one). `_admitting` is removed and `setUp` is added.

**2. Does the module-wide cap hide anything?** No.
- **Nesting:** cap in a test body `1000`; inside `_queue_web_reports` the landings record `cap0/overflowed`; after the inner patch exits `1000`; after the test's cleanups `20`; at process end `20`. `mock.patch.dict` restores each snapshot in reverse order, and the `setUp`'s `addCleanup` runs after the inner `with` has exited.
- **Two queue tests, `setUp` active and as a no-op:** `stopped_a_queued` and `contradicted_queue_row` both give `ok` in both modes. Each records `cap0/member_web/overflowed` for its queued landing either way.
- **Whole module as written:** `Ran 25` / `OK`.
  - Landings at the bare cap 20: `0`.
  - Every `overflowed` landing comes from a test's own cap-0 patch (four tests).
  - Window before the legacy test: `22`, cap in the body `1000`.
- **No other reader of the cap is touched:** the drain does not read it (`drain_overflow` is bounded only by `limit`), and the module never calls `headroom()`.

**3. Sabotage S9 (the `setUp` patch made a no-op), whole module:**
- `[S9] window before legacy: 22 | cap in body 20`
- `FAIL: test_web_authority_stopped_legacy_reports_still_land`, `AssertionError: Tuples differ: (200, 'queued') != (200, 'admitted')`
- `FAILED (failures=1)`

So the patch is load-bearing.

**4. Door 4941's round-5 entry is not in `fd1c/` yet** (I checked at 13:40 IST), so I judged the maker's claims instead:
- **True:** the legacy test's AST equals base; 0 base functions changed; `_admitting` calls 8 → 0; the two base tests' inline patches are untouched; default-order window 22; S9's failure.
- **Not on my definition:** their assertion count of 226 → 226. I count 227 → 227; the definitions differ, and neither of us found a change.
- **Not run by me:** the reversed and eight-unpatched-last orders, and the other three modules.

## BLOCKING
**None.**

## Advisory
- **A1. Re-run my round-4 item 5 against 4941's round-5 entry when it lands.** In particular, its line about the other landing tests should now say that all of them raise the limit through `setUp`. That is true at this tip: 0 landings at cap 20.

## Could not verify
- The reversed and eight-unpatched-last orders.
- CI's Python 3.12.
- 4941's round-5 entry, which has not arrived.

SAFE
