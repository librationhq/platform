# Acceptance tests v4: usage before and after the identity limit

2026-09-20. T0/off-cliff independent static review. I authored none of this test correction or the current acceptance products, fixture, relay or launcher. Earlier unchanged retained-pass/fixture ancestry remains disclosed, not independently reapproved. No target import, SQL, Docker, network or runtime execution occurred.

**Disposition: no material defect found in this exact test-only successor. Suitable for the separately reviewed bounded rerun; no runtime pass claimed.** The failed v3 outcome `d35e4998c5d7c4b465c523d640ca3f52867a07baa9f2883e7150b7b60caa15a5` remains preserved. That run observed unknown usage in the pre-usage overflow case; it did not prove an already-observed count was lost.

| Input | SHA-256 |
| --- | --- |
| `tests/test_acceptance_v4.py` | `a34015e05b0b6bf879eb61c52c249dfe938de04c69c2d665ebc7be9bf851d2f1` |
| `tests/PREPARATION-v4.json` | `4d1181ca7d95ec3a014a3ef5068f70f569aac8d8d871c79cd33ffc72f9987fb2` |
| `tests/BINDINGS-v4.json` | `db06da0444697f79df44db0e3d2babf5e53075d900e5c010bda321ad6a7d8d4a` |
| `tests/test-identity-usage-v4.patch` | `360abd316a515554e1d2199240c1bedba78b23ff5254c48e1b2c7eb5ed88922d` |
| `tests/README-v4.md` | `b25d187a46be5f5f8ec2ec1ca4413dbb4c3a72e73da878d45e6bc86f0f8c8f3b` |

I read the full changed block against the actual base `frames` helper, bounded wire observer, streaming stop and composition fact projection. The last method selects the OpenAI-compatible fixture: index 1 is before usage; index 2 is after the existing usage frame but before `[DONE]`. The two schedules therefore exercise different actual observation histories without repeating usage or changing the identity cap. The initial model consumes one retained identity; distinct fingerprint frames eventually exceed the same 32-identity limit in either schedule.

The original pre-usage overflow now requires `(None, None)` and `unknown` sources. The added after-usage overflow requires `(17, 5)` and `reported` sources. Both compare transport-observation counts with settled receipt facts and require overflow, exactly 32 retained identities, `observation_limit`, `identity_limit`, transport-error classification and nonterminal flags. Both retain acceptance refusal, zero run/event/association rows and unchanged health during the attempted acceptance. No producer continues past the limit; the test neither fabricates later usage nor estimates unknown values as observed counts. Other identity modes keep the original `(17, 5)` assertion, and the independent large/zero/missing/invalid usage cases earlier in the method remain unchanged.

The patch equals the actual whole-file diff. AST comparison confirms that only `test_wire_identity_minimization_and_int64_per_field_usage` changes; the other seven acceptance methods and every helper are identical. There is one additional subcase, not another method, and 168 assertion calls. Original nine composition methods remain untouched.

Preparation changes only this selected test alias and provenance/descriptive metadata. Exact identities and ordered SQL are unchanged: 37 whole modules, four empty initializers, 144 SQL inputs and 17 unique methods. Source02, the fixture/relay, runtime, ports and guards remain unchanged. The module digest is `c8ac6d0339f0414a4faafde60c4b7c2d13107b2dbdd3c6da3e7c897b072a6c63`; SQL digest remains `3840e31782a77a7d1460a682729b5168d49f655b50d1d1d57e94a0c7a133761b`. All 241 structured reference occurrences / 220 unique paths in preparation and bindings rehashed without mismatch.

The required next evidence is a fresh exact instrument run and saved-outcome audit. This correction resolves an incorrect expected observation history; it does not retroactively pass v3 or establish real provider identity, production authority, full pipeline/worker integration, metering completeness, late safety, landing or platform completion.
