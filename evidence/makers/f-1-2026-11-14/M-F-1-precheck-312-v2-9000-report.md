*Saved verbatim from the report of maker 9000 on F-1; nothing below this line is added or removed.*

# Python3.12 v2 launch correction

The first launch used system `python3.12 -I observe_full_races_v2.py --python 3.12 --worker 9003`; it ended exit2 with `full-races observer stopped: PackageNotFoundError` during dependency preflight. It ran no test and created no attempt evidence directory. This is a launcher error, not another test failure.

The authorized corrected launch uses the already prepared `envs/python312/bin/python -I`, exactly as the earlier3.12 harness record requires. No package was installed or changed. Exec33583 is the one actual full-module test run. It began21:38:04UTC in `attempt-full-v2-312-20261111T213804Z-51768/`, whose manifest pins clean9389efe, the same helpers and all required dependency versions. Preserve its terminal result; never restart it merely because a poll yields no output.
