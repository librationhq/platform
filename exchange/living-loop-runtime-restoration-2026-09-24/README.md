# Restore the purged living-loop runtime

Maker: Claude Code (Opus 5.5). It acted as the accountable hand under the founder's live command of 2026-09-24. This is T0/off-cliff work.

**DISABLED** until an independent review exists as `RESTORATION-REVIEW.md` and its sha256 is passed on the command line. No maker approval counts.

## Why

macOS's nightly clean of `/private/tmp` removed files from `/private/tmp/libration-living-loop-runtime-a616srbn`, measured 2026-09-24:

- 552 of RUNTIME-v2's 574 runtime files are gone;
- all 16 staged wheels are gone.

Nothing else changed. All of the following still hash as recorded:

- the Homebrew interpreter, stdlib, OpenSSL and CA bundle;
- the macOS version file;
- the eight evidence files that RUNTIME-v2 binds inside the c380 worktree.

Every instrument that binds RUNTIME-v2 refuses in this state, including the source12 dispatch11 instrument.

## What `restore.py` does

1. It verifies every input by sha256 and byte count:
   - the reviewed original `INSTALL-PLAN.json` (`8d90867c…`);
   - `RUNTIME-v2.json` (`9b9aca92…`);
   - `STAGED-WHEELS.json` (`e27ac0df…`);
   - `requirements.proposed.txt` (`49e62c6a…`);
   - the interpreter (`30b2a6bf…`);
   - the bundled pip seed;
   - the 16 wheel sources, which it takes from the local pip cache. No wheel is downloaded.
2. It refuses unless its argv, environment, timeouts and target mirror the reviewed original installation exactly. The one difference is that `-r` names this checkout's byte-identical requirements file.
3. It inventories the purged remnant, then renames it to `…a616srbn.purged-remnant-2026-09-24`. Nothing is deleted.
4. It creates the scratch and copies the wheels. Then it runs the two reviewed commands verbatim: offline, hash-required and no-compile. Each is bounded at 60 s in its own process group.
5. It records PASSED only if all 599 closure entries hash exactly as recorded: 574 files, 16 wheels, 5 installation-evidence and 3 host-evidence files, and the interpreter.

## What a result means

**PASS.** The bytes that the 2026-09-19 qualification (`run04`) measured are back at the same paths, on the same host. This is not a new qualification, and it establishes nothing about any product code.

**FAIL.** Preserve everything and do not use the runtime. Every instrument that binds RUNTIME-v2 stays refused until a reviewed runtime successor exists.

## Invocation, after review

```bash
/opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -I -B \
  exchange/living-loop-runtime-restoration-2026-09-24/restore.py \
  --plan-sha <sha256 of RESTORATION-PLAN.json> --review-sha <sha256 of RESTORATION-REVIEW.md>
```

## Known limits

- **The restored runtime lives in `/private/tmp`.** The same nightly clean will purge it again once it goes unused. Restore it, then use it promptly. Moving it somewhere durable changes every runtime pin and needs a reviewed successor chain. That is deliberately not done here.
- **RUNTIME-v2 binds eight evidence files by absolute path in the c380 worktree.** They match today. Leave c380 intact until every run that binds RUNTIME-v2 is done.
