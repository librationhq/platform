# Independent readiness — route-source SQL rehearsal

**Bounded readiness approved; no runtime executed by this reviewer.** I authored the separate case-access API tests, but none of this route-source SQL supplement or runner. Full new runner, fixture, contracts, README and preparation were read. No material blocker was found for these six serial SQL groups.

Subject bindings:

- `run_sql.py`: `e54317512b04cf2e6c852f8ccf334b3ce5d034205bfe03fd4c22ff36acd90649`.
- `SQL-BOUND-FILES.json`: `4f7e1e0531c7fdca36b7cbd6684198452ef0062ab682537123db3c2cc249d4d3`.
- Route projection: `051bf6608bf9691122aaa381d7a9372a8752d3387bb2478656d9d5ec748b2b8f`.
- Fixture: `655b5f9686d5ed52c0f762f633b9e182a319711204c3ae48fc79a421de42c0b2`.
- Contracts: `2c0428d1e59635910f869a2ce110674db566555b6debf4162781c41392ffc49a`.

Static isolated-stdlib reads/hash checks verified all **146 unique file bindings**, **135 unique ordered SQL inputs**, and the exact 133-entry prefix plus matching hashes from prior manifest `5c8d53f0d30a1fb187f1a764a0ba583a3dcbea0a3a834e401ee727944f21111a`. The appended inputs are only the projection and fixture. Six ordered PASS strings match contracts and preparation. All selected SQL bytes are bound; no old case contracts are executed.

An initial reviewer assertion unnecessarily required every predecessor's unused test/document/evidence binding to remain in the new manifest and failed. Inspection established that those entries were deliberately omitted; the required SQL prefix and its hashes are unchanged. The corrected finite check passed. This was a reviewer-instrument assumption, not a candidate execution or source failure.

Exact text comparison with predecessor runner `0d4c7bf9cf49b76205d7d5a9584bfd40fb269569286c1603f94df655aad8a33d` verified only three substitutions: worker4343→4344, manifest digest, and scope description. The runner enforces cached Python3.12.14 `-I -S`, hashes its declared binaries/inputs, refuses an existing worker, uses the fixed cached image with `--pull=never --network=none`, no published ports or mounts, and bounded synchronous Docker children. Main work has a 240-second bound; cleanup has separate bounded calls. Cleanup checks its random ownership label before removal and confirms absence. Final success requires exit0, all six markers in exact order, complete drift checks, no drift/interruption and owned-worker absence.

The tests use actual ordinary-role permission denials, strict positive-row reads, NULL-rejecting assertions, exact SQLSTATE/message refusals and commit/rollback boundaries before PASS. They intentionally test structural claims, not authenticated producers. **This approval permits only the described rehearsal readiness:** it establishes no executed pass, Python responsibility/case API/CAS/digest/replay, ownership registry, actual concurrent SHARE blocking, source-fence18 result, protected storage, production authority, activation or landing. Root owns eventual execution and outcome inspection.
