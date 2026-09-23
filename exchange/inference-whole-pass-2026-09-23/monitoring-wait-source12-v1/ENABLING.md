# Enabling successor — source12 worker adapter

*This is off-cliff (T0) and holds fictional data only. It was made 2026-09-24 by the accountable hand, Claude Code (Opus 5.5), which is not its checker. The disabled pair, `run_db.py` (`cf94dda5…`) and `SELECTION.json` (`d7df3d80…`), is unchanged. This follows source11's in-place precedent (`../monitoring-wait-source11-v1/enabling.patch`).*

## Why it is allowed now

The disabled adapter's README requires a separately reviewed successor to bind "any actual current component PASS and independent outcome audit" before enabling. That PASS now exists: `../candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md` (`06f70c71…`) ends `PASS CONFIRMED`.

## The delta

- **`SELECTION-enabled.json`** (`bd68aa8c…`) differs from `SELECTION.json` in six keys, and only those:
  - `execution_enabled`: true.
  - `required_reviews`: the source, test and launcher reviews the runner's own refusal names ("bind independent source, test and launcher reviews"), as in source11's precedent:
    - `candidate12/SOURCE-REVIEW.md` (`49dbe0fb…`);
    - `tests/WHOLE-REVIEW-v2.md` (`c46bb8c7…`);
    - `monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md` (`7b671beb…`).
  - `component_prerequisite`: `status` ESTABLISHED, `actual_outcome` the dispatch11 audit (bytes + sha256), `current_pass_established` true, and a new `next_step`. `bindings()` walks every selection reference, so the runner verifies the audit's bytes at run time.
    - This departs from the adapter door's F-4, which asked for the audit as one of the three `required_reviews`. The runner's contract names those three kinds, and the audit is bound either way.
  - `unmet_prerequisites`: [].
  - `enabling_boundary`: the launch conditions below.
  - `scope`: the leading "DISABLED" is replaced, so the run records do not repeat dispatch11's P3-A.
- **`run_db-enabled.py`** (`833c050e…`) is `run_db.py` with its docstring changed and with `SELECTION` / `SELECTION_SHA` naming the enabled selection. `enabling.patch` is the whole diff.
- **Unchanged:** the method, the test bytes, the clocks, the SQL160 set, the sampler, the guards, the ports and the child480/parent600 bounds.

## The launch — one run, `launch-enabled.sh`, in this order

1. **The gates.** `run01` must be absent. The exact runner and selection bytes must match. `ENABLING-REVIEW.md` must end `SAFE TO ENABLE` and name both digests.
2. **`latency_probe.py`.**
   - This is the latency analysis's H3 (`evidence/maps/worker-latency-analysis-2026-09-24.md` §3c, §4c).
   - It uses one owned container of the pinned image, which it removes by id.
   - It records the median loopback round trip and gates at 1.5 ms or less. By the analysis's model, a healthy source12 pass at 1.5 ms is about 6.2 s against the 10 s barrier; it would clear up to about 2.6 ms.
   - A slower state means no launch, and nothing is consumed.
   - The run's own wait sampler records the in-run latency independently.
3. **`../precheck/precheck_instrument.py` must be CLEAN.**
   - This check is essential here. `parent-480.py` creates `run01` before `bindings()` runs, so any refusal inside the instrument consumes the one run slot.
   - The adapter door's line "runtime purge (early refusal, no run consumed)" is wrong on that point.
4. **The pre-warm.** The child's exact flags are timed three times, and the warm start must be under 150 ms. The timed command is printed verbatim, curing dispatch11 audit P3-1.
5. **The invocation.** It is printed together with the enabling review's sha256 (curing P3-2), then exec'd. The supervisor must allow at least 700 s.

**Probe witness.** The probe was exercised once at 2026-09-23T20:33:29Z, before any review: median round trip 0.368 ms, `passed` true, container removed. That checks the probe; it is not a launch.

## What a result would mean

- **A PASS** would establish that the one worker method passed once on these bytes, in the recorded latency state. It establishes no AC-5 floor, no slow-state behaviour, no integration and no platform claim.
- **A FAIL** gets a diagnosis against the recorded latency state, not a retry and not a relaxed deadline.
