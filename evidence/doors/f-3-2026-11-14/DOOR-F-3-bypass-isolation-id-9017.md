*Saved verbatim from the report of door 9017 on F-3; nothing below this line is added or removed.*

# F-3 bypass door — container-ID cleanup correction

2026-11-12 IST. This preserves `ADDENDUM-V3.md` and `ADDENDUM-ISOLATION-CURE.md` as prior wrapper snapshots. The current outside-tree `units/9002/evidence/run_apply_isolated.py` hashes to `40005cb0a12fbc342acb538a21cd1f52f2eba1f8235aa4bd7af81956d4522bb7`. I read its full current source and the harness's two removal sites and single `docker run` site; I ran no Docker or product tests.

The wrapper still skips only the first exact initial `docker rm -f -v` call on `spine-scratch-pg-9006-f3`. After the successful `docker run --name` call, it requires stdout to be one 64-character lowercase hex container ID and saves that ID. The later exact cleanup call is redirected to `docker rm -f -v <saved ID>`; if no ID was saved, cleanup by name is refused. Other harness subprocess calls, SQL, migrations and assertions delegate unchanged. This is a deliberate invocation wrapper, not a byte-identical invocation of the original harness.

This closes the prior final-cleanup-by-name race: if the owned `--rm` container exits and another process takes its name, cleanup targets only the original ID and cannot remove the new claimant by that name. A collision at `docker run --name` still fails before the harness enters `try/finally`. Exact limit: if Docker successfully creates a container but returns malformed or missing ID text, the wrapper raises before the harness's `try/finally`; it will not delete a stranger, but may leave its own container for manual investigation. The ordinary Docker `run -d` path is expected to return the ID. No live execution or final F-3 bypass verdict is claimed.
