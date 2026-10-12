*Saved verbatim by the orchestrating hand from worker 4942's fourth SubagentHandback message, round 4 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:23 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4942, round 4: bypass door for the base-test edit at `e6606a2b3`

The base-test edit weakens nothing and opens no bypass, but one line of door 4941's drafted register entry is false and must be corrected before the entry is written (item 5, A1).

**How I tested:** the tip is `e6606a2b39acfa5b9fd255a765679bbca3e4462b`, with 0 porcelain lines before and after. I ran with `python3 -P` and `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4942`, one module per call; the previous tip `217e84054` ran from a `git archive` copy in scratch. Scratch is deleted. Container count for 4942: `0`.

## 64(b)
**1. Every check, before and after.** My definition: each `self.assert*` or `self.fail` call site, counted in the test class by AST.
- Tests: 16 at `410cb41a0`, 25 at the tip; 0 removed, 9 added.
- Checks in test methods: 126 → 211. Checks in all methods: 133 → 227.
- The only base method whose AST changed is `test_web_authority_stopped_legacy_reports_still_land`. It has `checks base 3 tip 3 multiset-equal True`, and its body is now one `With: self._admitting()` whose inner body equals the base body (`True`).

**2. Does the raised cap hide anything?** No. Before the control I landed 21 reports in the shared window. All results are from the test as written:

| run | result |
|---|---|
| control | `PASS` |
| sabotage: `_join_drain_operation` re-raises (stopped authority blocks legacy intake) | `ERROR Unavailable` |
| restored | `PASS` |
| wrapper made a no-op | `FAIL Tuples differ: (200, 'queued') != (200, 'admitted')` |
| sabotage: a stopped authority queues at whatever the live cap is (`window_counts` returns the patched cap) | `FAIL … (200, 'queued') != (200, 'admitted')` |

So the cap cannot mask a queued answer, and the wrapper is load-bearing. Window just before the test, default order: `19` at `217e84054`, `22` at the tip.

**3. `_admitting()`.** It is not a base helper: it arrived with `e31361ace` (`:674-680`). Six tests call it. Its effect is the same patch that two base tests write inline, `mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1000})`.

**4. The `AttemptUnsent` path, attacked.** I armed a commit fault that does not land:
- **Holder:** `503`, own words read-only, fault fired 1, row `ISSUED`.
- **Stranger, forged cookie:**
  - HTML: `200`, a fresh form with only the stranger's own words; holder words `False`, holder's id `False`;
  - JSON: `403`, bare page.
- **Stranger, no cookie:** the same as the forged-cookie case.
- **Fault fired for strangers:** `0`.
- **Stranger GET of the holder's receipt:** `503`, no words.

`AttemptUnsent` is raised only after `eligible(secret=…)` has passed.

**5. 4941's drafted register entry, line by line.**
- **What changed:** true. The commit and branch are true. "By maker 4937" comes from the reports, not from the bytes.
- **Why, the measurements:** 19 and 22 are true (re-measured above). The no-op failure is true.
- **Why, "Every other report-landing test in the module already raises the limit for itself": FALSE.** Eight tests land reports at cap 20, unpatched. The window before each, at the tip, in order: contradicted_queue_row 3, slow_composer 10, every_native_page 13, family_12 14, family_1 15, family_6 16, family_7_fault 17, family_7_resend 18.
- **Checks before and after, and the sabotage:** true.
- **"Reversed and report-landing-first orders pass":** I did not run those.
- **Doors:** "third door: owed" is answered by this report.
- **Revert:** true by inference (window 22 measured, and the no-op fails).

## BLOCKING
**None.**

## Advisory
- **A1. Correct the false line before the hand writes the entry.**
  - Suggested wording: "Two other landing tests raise the limit inline and six use `_admitting()`. Eight still land unpatched, the last at 18 of 20."
- **A2. The order dependence the wrapper cures remains latent in the eight unpatched tests.** The last of them runs at 18 of 20, so two more landings sorted before it would turn it red the same way.
  - Cure: one module-level `setUp` that raises the limit for every test, as its own register entry.

## Could not verify
- The reversed and report-landing-first orders.
- CI's Python 3.12 and its timing of the window.

SAFE
