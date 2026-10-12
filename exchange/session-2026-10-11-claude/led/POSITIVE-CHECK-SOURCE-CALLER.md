# The positive `check_source` caller — frozen before any run (Q93 clause 3; packet `composition`/`source_admission` "positive_caller")

Written by the accountable hand on 2026-10-11, before the LED composition existed on any branch. The packet requires "One separately source/command-qualified success caller; do not reuse the old negative wrapper that raises on unexpected success. No R7/refusal replay." This is that caller: one command, no wrapper, no assertion inverted.

Run from the root of the composed checkout (the one carrying the 25 selected LED changes on main `a2eed0dfb`), with the machine's `python3` (the R250 interpreter, 3.14.3):

```bash
python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"
```

Meaning. `tools/stranger.py::check_source` (main `a2eed0dfb`) reads `tools/stranger_sources.json`, refuses if the selection or coverage changed, and raises `stranger_capture.Refused('source differs from reviewed contract: <name>')` on the first file whose digest differs. Success prints one line and exits 0. A refusal is a traceback and exit 1, retained verbatim; it is adverse evidence and stops the dependent stage. No retry.

Qualification owed before the run: a different checker reads this file and the two sources it names, and states that the command calls the real function on the real register with nothing substituted. The hand runs it once after that, captures stdout and stderr whole to files beside this one, and records exit status.
