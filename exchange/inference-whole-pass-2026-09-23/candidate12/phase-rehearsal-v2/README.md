# Enabling-only successor of the source12 dispatch11 instrument

Maker: Claude Code (Opus 5.5), acting as the accountable hand under the founder's live command of 2026-09-24. This is T0/off-cliff work. **This note is a maker's claim, not a review.**

The disabled `../phase-rehearsal-v1/` is untouched. This directory changes only what enabling requires, generated mechanically from v1's exact bytes (v1's runner `7d4818a1…` and selection `6dce2dbd…`):

| File | sha256 | Change from v1 |
|---|---|---|
| `SELECTION.json` | `e9bca1377353e25f4420f931136f132386ef4e3768640f085d83430cf7848e4f` | See the list below. Serialization is v1's exact format. |
| `run_db.py` | `2310a3dc80dc630880502ccd5499493e6f8fdcad7af3dca6019f94c69e040ed7` | The docstring and `SELECTION_SHA` only. Every function is AST-identical to v1's. |
| `launcher.patch` | `40395bed4393409b85a2674775bc3d9d9b274e51d5aa480c9e89d8d8c2df8eb8` | The unified diff v1 → v2 of `run_db.py`. |

The selection's changes are exactly these five keys:
- `execution_enabled` is now `true`.
- `required_reviews` binds exactly three reviews, as the runner's `main()` requires:
  - `../SOURCE-REVIEW.md` (`49dbe0fb…`);
  - `../phase-regression-preparation/SOURCE-TEST-REVIEW.md` (`5299ac17…`);
  - `../phase-rehearsal-v1/INSTRUMENT-REVIEW.md` (`2ee72e00…`).
- `format` and `unmet_prerequisites` are made truthful.
- `disabled_predecessor` binds v1's runner and selection.

Every other key is byte-for-byte v1's.

## Not to be invoked until all of these hold

The instrument review's §8 sets these conditions.

1. **An independent enabling-only review** of these exact bytes returns its approving verdict. Its sha256 is recorded with the run.
2. **The runtime is restored and proven byte-identical to RUNTIME-v2**, via `exchange/living-loop-runtime-restoration-2026-09-24/` with its own review and result. The second instrument lens then confirms that its P1 is cured.
3. **Immediately before invocation, all of the following:**
   - an out-of-instrument, read-only drift pre-check of everything `bindings()` and the runtime helper will demand is clean;
   - no `spine-intake-test-pg-*` or `spine-scratch-pg` container and no `run_evals`/`statespec_shards` process is running on this machine;
   - the selected interpreter has just been pre-warmed. This is the control for the instrument review's P2-2, the stdin-retry hang.
4. **The invocation itself:**

   ```bash
   /private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python -I -S -B \
     -X pycache_prefix=<absolute path of this directory>/parent-pycache-absent \
     <absolute path of this directory>/run_db.py \
     --runner-sha 2310a3dc80dc630880502ccd5499493e6f8fdcad7af3dca6019f94c69e040ed7 \
     --preflight-result-sha e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132
   ```

   Run it under a supervisor that allows more than 420 s plus cleanup.
5. **One run only.** Consume it and verify the owned container is absent. The independent outcome audit reads the saved outputs themselves, never `passed` alone, before anything else runs.

## What a PASS would establish, and what it would not

**A PASS would establish only** that the 11 selected methods pass under all of these conditions:
- on exactly the bound bytes: 41 aliases, of which 34 are prospective modules under `exchange/`;
- on the bound 154-file schema: 123 landed migrations plus 31 unlanded `exchange/` SQL files;
- with the fictional role;
- on this host-bound runtime;
- under real clocks.

**It would not establish:**
- source12 worker behaviour;
- AC-5 or arrival-to-visible timing;
- integration into `packages/` or the landed migration chain;
- provider or model qualification;
- Q5 responsibility;
- platform completion.
