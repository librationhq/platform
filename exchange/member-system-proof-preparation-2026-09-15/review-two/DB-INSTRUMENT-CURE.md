# Cancellation cure — source follow-up, probe prepared

Reviewed successor `run_db.py`
`5b3bdd713718cdfe4788a63c6c7620d7c8d863657a8fe34eef47535541cec0ab`
against preserved predecessor `b0af236a…`. The reported P1 is addressed in source:
the installed handler records cancellation without raising into `finally`.
Main Docker operations check that flag around bounded calls; child waiting polls
within its deadline. Cleanup calls continue, and a recorded interruption prevents
success. This is source reasoning, not signal/runtime evidence. Frozen DB bindings
and the actual producer/exporter tests still require their separate review.

`DB-INSTRUMENT-CANCELLATION.py` hashes both exact subjects, extracts their actual
parent and handler ASTs, and uses inert Docker/process/socket/clock boundaries.
It directly invokes the handler during modeled post-TERM waiting, then checks
SIGKILL, reap, labelled disposal, scratch-cleanup ordering and durable failure
evidence. It creates only new evidence directories here; it starts no process,
container, socket or OS signal. The predecessor is expected to fail this probe;
the successor is expected to pass. **Neither has been run by this reviewer.**

Prepared commands for root, from the repository root:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/member-system-proof-preparation-2026-09-15/review-two/DB-INSTRUMENT-CANCELLATION.py --subject predecessor --run cancellationbaseline01
/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/member-system-proof-preparation-2026-09-15/review-two/DB-INSTRUMENT-CANCELLATION.py --subject successor --run cancellationcandidate01
```

Probe SHA-256: `cd9443923f6430f1bee7b0d1af96e97adbe0672a3ec3fe5c785859ffa52a46df`.
Only Python AST syntax was checked. An exact-subject mismatch stops before output
creation; final manifest-hash seating will change the runner's digest and must be
recorded separately. Prior reports and refused source remain untouched.
