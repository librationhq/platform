# Independent LivingLoop run05 audit

2026-09-19 · retention_schedule_review · T0/off-cliff saved-evidence audit. No rerun, target import, SQL, Docker, network, product or launcher mutation occurred. I independently reviewed the launcher delta; I authored the unchanged intake candidate, so its source approval remains the separate review already bound in this run.

**Actual result remains RED: eighteen methods ran, seventeen passed, one errored, zero assertion failures/skips/expected failures/unexpected successes.** The test transcript reports 16.438 seconds. This is neither eighteen passes nor full-platform acceptance. All three prior correction-origin HTTP 409 failures are absent from these execution results; the expired-apology and second-arm methods now pass, and the incident journey reaches its later anchoring assertion before erroring.

| Saved artifact | SHA-256 |
| --- | --- |
| `run05/parent-results.json` | `955a061e34d1f47537f936d065641ee5c8ab62108951d2520a785c8c536d1276` |
| `run05/child-results.json` | `9d96a29003cc2b660de27856be5f8033725bcfd697bdc09c45ce1c7c4d407b5f` |
| `run05/tests.txt` | `7c9233a0ea7931ec7d797e9057b418c90504d0a18b88a95fd5a9f82bf2745584` |
| `run05/child-terminal.txt` | `c6e980b822563fe7e1a8cb525419993ccd45dd2ad8e6892120980791b3b2f53b` |

## Observed error and inference boundary

The sole error is `KeyError: 'chain'` in `test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, selected test line 1135, while evaluating `b8["chain"]["anchoring"]`. The enclosing assertion therefore did not execute. The subsequent exact two-card anchor count, next-beat non-reanchoring and later failure legs in that same method were not reached and receive no credit. Earlier assertions in the method and the seventeen other completed bodies remain actual evidence. The terminal explicitly records the incident's confession POST returning HTTP 200.

The saved output does **not** include `b8["errors"]["chain"]`, nor does the child record include process-audit refusal observations. Consequently the precise underlying exception was not observed in these saved records. The two printed beat summaries belong to other calls and cannot supply the missing `b8` error.

Source inspection gives a concrete plausible cause, explicitly an inference: the selected worker `_seal` calls selected `checkpoint_card`; with a supplied fake signer and no trusted CA, anchor `checkpoint_card` calls `make_query` before the signer. `make_query` invokes `subprocess.run(["openssl", "ts", "-query", ...])`. This v6 child audit raises `RuntimeError("Test child process launch is forbidden.")` for `subprocess.Popen` and all other listed process launch events. Worker `organ` catches exceptions, omits the organ's result and stores an internal string under `errors["chain"]`. That path would produce the observed absent key, but an earlier SQL/anchor exception could also do so. The exact missing exception must be observed before claiming this run reproduced the process-denial cause. No actual OpenSSL query execution or TSA qualification is established here.

## Bound execution and cleanup

The parent records exact reviewed runner `c741aed564ae754fe7b32af460fd707ec5e4dae3ba03cfe611b0ae3471aa3ab6`, selection `08433d4190129783579abe190030fa61f15e0d033c8ccd60bd30adc0fdc1044c`, runtime-v2 `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` and passing runtime prerequisite `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`. I checked those source bytes and all parent output hashes. All eighteen discovered IDs equal the frozen selection.

All 138 applied SQL bindings and all 94 selected module bindings match their current bytes; each selected module's actual observed origin matches its named source. The schema application commands succeeded. Three earlier `pg_isready` attempts returned 2 while the fresh server started; the later readiness/application sequence continued successfully. Those are startup observations, not product test failures.

I independently rehashed all 604 observed runtime files without mismatch. The child records 642 module origins, fourteen hash-bound native images before and fifteen after imports, and the same two separately observed macOS host images. Public default CA file/hash and directory identity agree before/after subject import and at finalization. Startup/runtime/input drift and cache creation are absent. This retains the established host-trust and CA-directory-content limitations; it is not a new TLS or native sandbox claim.

Nine actually registered fictional loopback provider endpoints are recorded. The two `api.anthropic.com:443` attempts were refused before DNS resolution; this measures the combined rehearsal guard rather than proving the original connect wrapper alone prevented DNS. There are zero unclosed provider listeners, no added live threads, and no leftover thread cleanup entries. Absence of a process-refusal field must not be rewritten as zero process attempts.

The parent reports child exit 1, child reaped, no interruption, 39.708093 seconds total; the child reports 18.217566 seconds. Saved inspection verifies the same name/owner `994295dde5694d7fa5ebe9e4c3713e6b`, exact cached ARM image, container `5b7e400a74eed892f2fb7287cd50a505e6c433b78a667fbbde6b16f6e3a4989e`, loopback 9856, 1 GiB / 2 CPU / 256 PID bounds, and no host bind mounts. Removal targets that exact inspected ID, returns 0, and the following exact-name query returns empty; `owned_container_absent` is true. Cleanup therefore has saved command evidence, not only a claimed flag.

## Smallest next diagnostic change

Preserve this RED output. For the next separately reviewed bounded successor, append a bounded process-refusal observation **before the existing audit raise**: the event name and a sanitized executable/command classification are sufficient; do not copy environment values, query bytes or arbitrary arguments. Overflow should fail explicitly rather than discard evidence. Keep every current denial unless a distinct exact executable lane is separately prepared and reviewed.

To capture the swallowed worker result without replacing a product callable or competing with the existing expiry trace, change only the test's existing `_beat` helper to retain the actual `worker.beat(...)` return in a local variable, report its `errors.get("chain")` and current test identity through a bounded launcher-owned observation callback, and return the identical object. This fictional diagnostic belongs in rehearsal evidence, not routine product logging. The eighteen method bodies and all assertions can remain byte/AST unchanged. A narrow query-execution lane may be prepared separately, but neither inferred cause nor this recommendation authorizes broad process execution or turns an unobserved exception into a measured one.

The passing method results remain confined to the actual selected fictional administrator, real local PostgreSQL/API/worker code and declared scripted provider/model/SMS/TSA seams. Current card-specific authority, protected storage, complete correction/owner regressions, real provider/model/SSO/TSA behavior, browser/static UI, migration landing and activation remain separate obligations. Earlier RED records stay intact.
