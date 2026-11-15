*Saved verbatim from the report of door 9017 on F-3; nothing below this line is added or removed.*

# F-3 bypass door — isolated apply wrapper cure

2026-11-12 IST. Read-only follow-up to `ADDENDUM-V3.md`, preserved as the prior wrapper snapshot. Current `units/9002/evidence/run_apply_isolated.py` SHA-256: `243e24089e35b83a76f4fc043c65483c3599ea482dd0af3fb2dca4e45034a0a2`. No runtime or Docker call was made here.

The wrapper still pins all ten candidate source paths and substitutes `spine-scratch-pg-9006-f3` for the harness's `CONTAINER` global. It now also intercepts `module.run`: **only the first call with args exactly** `("docker", "rm", "-f", "-v", CONTAINER)` returns a synthetic successful `CompletedProcess`. This is a real setup change from the byte-identical harness invocation described in the earlier addendum. Other `run` calls delegate unchanged to the pinned harness function; no SQL, assertion, migration, probe or other container-name use is changed.

The harness then executes `docker run --name` with `check=True`, before entering its `try/finally`. Docker's name claim is atomic: if another container has taken the owned name since preflight, this run refuses and the harness never executes its final removal. Thus the prior **preflight-to-initial-removal race is closed** for this invocation. The later `finally` removal is not intercepted after the first skip; it executes on a successfully claimed name.

Exact remaining limit: final cleanup addresses the name, not a captured container ID. The harness starts its container with `--rm`; if it exits and releases its name before the `finally` removal, a different process that claims precisely that same name in between could be removed. The unique F-3 name makes this narrow, but the wrapper does not prove exclusive ownership through cleanup. Neither this race nor an actual apply result was observed or tested here. Final bypass verdict remains pending terminal evidence and final source bytes.
