# Source-fence runtime draft review

T0/off-cliff; independent source review only. No candidate imports, tests, SQL, Docker or services executed.

**Disposition: bounded draft acceptance. This is not execution readiness.** The complete draft and its exact diff against the previously reviewed opening runner show no new lifecycle defect. The manifest remains deliberately unbound; `UNBOUND-FREEZE-REQUIRED` cannot equal a SHA-256 digest, so input validation prevents launch.

| Input | SHA-256 |
| --- | --- |
| `source-fence/run_db.py` | `a6a80f8c9f0c5c87c6377b94a22933a460c128462aa21806f58119e0c7269672` |
| `opening-transaction/run_db02.py` | `4fce09020c3a7c33ee9f9cbe4505738905adf9f042c7f4075a9a57824ad70773` |

Both hashes were independently recomputed. `BASE.parents[4]` resolves to the actual repository root. The remaining changes are worker/port 4341/9842, owned names and labels, candidate/suite/ordinary fictional-role configuration, manifest name/hash placeholder and explicit scope text. The suite receives the two explicit local DSNs. No lifecycle, import-checking, disposal, success-condition or time-bound machinery changed.

The inherited runner requires the fixed cached interpreter and image, refuses occupied worker/port, uses `--pull=never`, loopback-only PostgreSQL and no host mounts. SQL calls remain bounded at 30 seconds; parent main work at 360 seconds and child at 120 seconds. The child uses a finite manifest import loader and sanitized environment; success requires the exact future frozen method count and zero skips. Cancellation is recorded without asynchronously interrupting finalization. Child process-group disposal/reaping, separately guarded final hashes, exact-label container disposal, scratch cleanup and durable results remain intact. These are source properties, not new cleanup observations.

Final readiness still requires complete review of the actual fence implementation, captured writer selections, ordered schemas, fixture privileges, independent tests and frozen manifest. No source closure, operator authorization, protected-reference validation, public acceptance, fairness/latency or proof qualification is established by this draft. No approval to execute an unbound or subsequently changed instrument is implied.
