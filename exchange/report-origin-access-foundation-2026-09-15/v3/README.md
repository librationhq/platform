# Report ancestry v3 — test discovery only

2026-09-15. T0/off-cliff, exchange-only successor. **The10 affected visit methods pass, and ordinary module discovery now finds exactly those10.** This is maker evidence for the test integration cure; independent recheck remains owed. The complete v2 runtime and both prior reviews remain unchanged.

| Artifact | SHA-256 |
| --- | --- |
| `source-manifest.json` | `4c62b0fac6e27eee12d45df001ebad252f1747e2f317035e57323908583ef678` |
| One-target `v3-only.patch` | `5f81334b72f9c3fddf1dec9c489cfbcf5906f3723757ea049a0d5b4967bf3d30` |
| `test_report_visits.py` | `0388379085b22b3623059e6777e2bb3b1eb5920755c8c7b3759c098ca02003a9` |
| Unchanged candidate0131 | `20406a23b240de40b1fddc7cc6738f7405e62391ce2c666b0ed4cd8970f14b5e` |

Reviewer one's frozen report (`v2/reviewer-one/REPORT.md`, SHA `74fa631613e4e1b4bc0adf18a0a943d3f0156a6ac83ceaefc38a3b428190327c`) established that importing `ReportOrigin`, a TestCase, caused discovery to repeat its22 methods in the visit module. The v2 runner's explicit class selection had concealed that integration cost without falsifying its41-method result.

V3 imports the fixture **module** as `origin_fixtures` and retains the seven named references through `origin_fixtures.ReportOrigin`. No TestCase alias is exposed in the visit module. `freeze.py` verified that every ReportVisits method body is AST-identical to v2; actual import checks establish that all seven shared helpers remain identical function objects.

`baseline-01` reruns ordinary `unittest.defaultTestLoader.loadTestsFromModule` against the unchanged v2 module:32 methods,22 overlapping the origin module; the discovery check exits1 without creating a database. `discovery-01` measures v3:10 visit methods,22 separately discovered origin methods, zero overlap. These import/discovery checks execute no test methods. `pg-01` then executes the **ordinary discovered visit suite**, without filtering it:10/10 methods passed,0 failures/errors,16.37 seconds including fixture lifecycle. It does not rerun the22 origin methods, the prior41 suite or the narrow-owner migration failure.

The PG run used Python3.12.14 and existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive worker4318/loopback9819,1GiB/2CPU/256PIDs and no pull. Absence/port/image preflight and label-checked container/volume removal are recorded; the container is absent. All input hashes were unchanged. The one-target patch actually reconstructed the final source with zero fuzz/offset. All v2 sources and60 historical parent bindings were verified unchanged.

`run.py --record=NEW` reproduces the finite10-method run. Add `--discovery-only` for import/discovery checks without Docker, and `--baseline` to reproduce the preserved v2 discovery failure. The manifest points at the exact unchanged v2 SQL/other sources instead of duplicating them.

There is no runtime or wording change, no new D10 classification and no authority grant. Historical128 plus isolated0131 remains a component fixture. Full maintenance-role/RDS installation, current numbering/P0 integration, current record/role/purpose authorization, complete retention, later wire work and the separate adversarial examination remain unqualified. This test-only cure does not erase the earlier refusals or claim landing/enactment readiness. No product, canon, Git, protected/parked data, providers or other agent files were changed.
