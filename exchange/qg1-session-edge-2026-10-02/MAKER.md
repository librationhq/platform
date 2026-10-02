# QG-1 D1 independent malformed-message witness — maker handback

## Basis and role

B is the independent D1 witness author and previously authored QG ordinary records, not authentication implementation. This is a T2 witness for the existing T3 authentication/person-data unit, cliffs 3/6. Engineering basis: founder-directed build, PR273 and the exact 8,834-byte D1 brief, SHA256 `916599b519d070bf64dffcd239f0a33fa5eb9182472398c4cc6298267a6214af`. R234 grants only the earlier completed record assignment. B does not accept this witness. F/root review before a different product maker repairs D1.

Candidate basis: W branch `codex/qg1-session-guard-20261001`, clean `438f7f13c766b9c214bfa8f14881817ae1b16a06` before changes; product checkpoint `9af00f68464b22a6a066f31b8e5426199b9acdbc`; original independent witness `438d4acfd2364fcbd132190d2e2e5a16bafa74b3`. No integration/fetch. Clock/pins checked at 11:06–11:07 UTC: Card assignment `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; Vision `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. Applicable E3.5 and E11.1 with Check/Why read before edits; existing whole plan/errata/door orientation reused.

Requested GPT-6.1 Sol High; independently observed served-model/effort telemetry unavailable.

## Exact change

Append only `MalformedSessionMessageTest(unittest.TestCase)` at test_session.py530–618. The entire incumbent 28,319-byte prefix and every incumbent AST node remain identical. No inheritance/setup from SessionSeamTest. All other tracked source, census, binding and ordinary record bytes are unchanged; exact zero-context diff is `witness.diff`. New evidence exists only in this directory. There is no authentication repair.

Five explicit message labels: latin1, greek, replacement, high_surrogate_pure_string, low_surrogate_pure_string. Each is tested both at real `_verify_token` and direct real `require_operator`. The expected parser outcome is None; expected dependency outcome is the exact status/detail/headers of explicit missing-session flat401. `_resolve_operator` and `_conn` are forbidden spies and asserted uncalled in finally; authentication functions are not mocked. The valid-token control uses incumbent fictional tenant and synthetic operator identity with default real clock, exact op/tid/iat/exp claims and TTL. ASCII part-count, mutated genuine signature and non-ASCII signature controls remain real. Minted tokens are never logged.

A static pre-run check corrected the new class's tenant reference to the incumbent imported db_util module before any run. The final frozen witness below, not the preliminary draft, was executed.

## Exact first execution

```
/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -S -m unittest packages.spine.tests.test_session.MalformedSessionMessageTest
```

cwd: `/Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform`.

New literal child environment, no inherited environment:

| Key | Value |
|---|---|
| PYTHONPATH | W followed by `:/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages` |
| PYTHONDONTWRITEBYTECODE | `1` |
| PYTHONNOUSERSITE | `1` |
| SPINE_SESSION_SECRET | `test-session-secret` — admitted fictional fixture |
| http_proxy | `http://127.0.0.1:9` |
| https_proxy | `http://127.0.0.1:9` |
| no_proxy | empty string |

The exact argv, fully expanded PYTHONPATH and environment are in frozen-inputs.json and first-run.json. The wrapper makes one subprocess.run with 240-second timeout, verifies frozen hashes and refuses existing first-run evidence; no fallback, old launcher, cleanup, copied auth, app stub, site/.pth startup or environment enumeration. The test initializer/socket tripwire remains intact. Interpreter bytes/hash/resolved locator and explicit cache directory presence are in the frozen manifest. Cache presence does not establish all package/native provenance; the actual selected import closure succeeded in this run only.

UTC start `2026-10-02T11:11:16.468512+00:00`; end `2026-10-02T11:11:17.196565+00:00`; monotonic 0.727726125042 seconds. Actual exit **1**, timeout **false**, stdout empty. Unittest: **5 methods, 10 error subtests, 0 assertion failures; 3 control methods passed**.

| Method | Actual result |
|---|---|
| test_non_ascii_message_returns_none | All five cases error: UnicodeEncodeError at unchanged session.py336 → _sign307 ASCII encode |
| test_non_ascii_message_dependency_refuses_before_directory | All five cases same encoding error, via require_operator546; both forbidden spies uncalled |
| test_valid_minted_token_preserves_claims | Passed |
| test_ascii_malformed_and_invalid_signature_refuse | Passed, four explicit cases |
| test_non_ascii_signature_refuses | Passed, ordinary and pure-surrogate signature cases |

This is the intended malformed-message red, not import/setup/cache failure. The direct dependency did not produce the required flat401 for those messages. No claim about observed HTTP transport/reach, successful directory lookup, DB-backed authentication or full app. Surrogate cases are pure Python-string controls. No product repair or second run occurred.

## Frozen identities and preservation

| Input | Bytes | SHA256 |
|---|---:|---|
| `packages/spine/api/session.py` | 45653 | `ab8445136da275c9b52d4a88192ecf3e5498cc37b89a1481b3138802ce532192` |
| `packages/spine/api/oidc.py` | 21633 | `2da5c13290a320587d0cc5972a6666d954282942981fe8334b8b22896c7e8134` |
| `packages/spine/reasons.py` | 5974 | `0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f` |
| `packages/spine/tenancy.py` | 8226 | `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24` |
| `packages/spine/tests/db_util.py` | 3843 | `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` |
| `packages/spine/tests/__init__.py` | 3966 | `ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` |
| `packages/__init__.py` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/__init__.py` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/api/__init__.py` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/tests/test_session.py` | 32558 | `76ca45929ddc3700caf642d88feac4415bba5c5ade7d2d12aadf2593fb226fae` |

- `capture.py`: 2132 bytes, SHA256 `8299983012aaedf3ed035c46fbf3e7091592dc03354d3699c5214844cdb96437`.
- `frozen-inputs.json`: 2999 bytes, SHA256 `406c1dfae69e6aac6d215daf027d9864cbc02fed5c4c4ff4d6585ac226183854`.
- `first-run.json`: 16313 bytes, SHA256 `e46996875951df35250c4bf5ddf9761cfc97b991644d8d3572f1950dd3ccdb13`.
- `witness.diff`: 4587 bytes, SHA256 `eef86c5be912f6c0e0cfeeca420f13234b0c06fee4340bf570d9033b42136795`.
- `preservation-checks.json`: 1747 bytes, SHA256 `dc8f4e098e85e0c78e8aa67c67b24711008c18d32094f10d6c4282164e014ed0`.

The supporting source door (9,377 bytes), exact citation clarification (1,391), local entry (6,821), cache locator (620), and PR273 were read. Selected executable source was read from exact candidate bytes: session178–869; oidc executable sections through438; reasons91–102; tenancy63–149; test initializer35–83; db_util import/metadata1–51; relevant incumbent test imports/setup/token controls. No db_util start/stop, full-app import, router/build_call, private installer, config or held source was accessed/executed. Some source displays were sanitized/withheld and one large display truncated; repaired selected spans were read, but this is not a complete raw unredacted reading receipt. Complete byte identities remain distinct from displayed reading coverage.

## Deviations, limitations and stop

An AST/docstring display incidentally emitted public dependency endpoint narrative before whole-line filtering. The identifier is omitted here. No credential value, private/held source or request was involved. An overbroad applicable-law display emitted repeated admitted public Check/Why spans and was truncated; a later exact read retrieved E3.5/E11.1. Two guessed public filenames were absent before the exact admitted locators were supplied; no held path was traversed. These are output/read discipline deviations, not guard refusals or product findings. No guard refused a step in this witness assignment.

Cost remains paused; Q22 retired; Q33 held. All worker/Docker/old-launcher, held SQL/reading52/private/vault/twin/config/credential, held verifier/external landing, maintenance, provider/model/paid/real-activation holds survive. F1 census and D2 ordinary-record attribution remain outside this assignment. No full suite GREEN, unit acceptance, landing, push, PR or merge is claimed.

The authorized normal local checkpoint will include only this class and this directory, with Landing-Basis naming the founder-directed QG build/PR273/exact brief. Its exact commit/status and final artifact identities are supplied in the maker's final; this pre-commit handback does not hash itself or invent its containing commit. STOP after that handback for independent F/root judgment before repair.
