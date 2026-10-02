# D1 independent witness verdict

**PASS at the bounded witness/intended-red scope.** The saved run exposes the unchanged malformed-message defect. No witness correction is required before dispatching the separate product repair.

I authored neither this witness nor the authentication implementation. This review was T0/off-cliff, read-only; I ran no code or tests. Requested GPT-6.1 Sol High; serving telemetry remains unavailable.

## Fixed candidate and preservation

Reviewed commit:

`e41e0ff92d728762cc3a7ee3aa0b6d32680e0710`

Parent:

`438f7f13c766b9c214bfa8f14881817ae1b16a06`

The exact diff contains the appended session TestCase and seven evidence files. I independently verified:

- All original **28,319 test bytes** are preserved.
- Every original top-level AST node is unchanged.
- The sole appended source node is `MalformedSessionMessageTest(unittest.TestCase)`.
- All ten frozen source hashes match committed bytes.
- Product session, census, bound journeys and all other tracked product/binding/sealed files remain unchanged.

The complete committed `MAKER.md` and preserved whole maker final were read. This verdict binds the fixed commit, not the moving worktree.

## Genuine intended red

The saved capture records:

- UTC: `2026-10-02T11:11:16.468512+00:00` to `11:11:17.196565+00:00`
- Monotonic duration: **0.727726125042 seconds**
- Exit **1**, no timeout, empty stdout
- **Five methods; ten error subtests; three passing control methods**

All ten traces identify `UnicodeEncodeError` at unchanged `session.py:307`, reached through `_verify_token:336`. Five additionally traverse the real `require_operator:546`.

These are the intended encoding errors, rather than import, cache, fixture or setup failures. The Latin-1, Greek and replacement cases are distinct from the two explicitly labelled pure-string surrogate cases. No HTTP reach or HTTP500 was observed.

## Witness strength

The authentication functions remain real.

- Parser cases require `None`.
- Dependency cases require the same status, detail and headers as explicit missing-session flat401.
- `_resolve_operator` and `_conn` are forbidden downstream spies, asserted uncalled in `finally`.
- Their assertions did not introduce or mask the recorded encoding errors.

The three passing control methods meaningfully constrain a false cure:

1. A genuinely minted synthetic token preserves its exact claims and TTL.
2. ASCII malformed and mutated genuine-signature inputs refuse.
3. Non-ASCII signature inputs refuse through both parser and direct dependency.

Thus blanket token denial would fail the positive control. The current malformed-message dependency cases still fail before producing their required401; that failure is retained honestly.

## Entry, discovery and capture

The frozen command uses the specified real interpreter, `-S`, and:

`-m unittest packages.spine.tests.test_session.MalformedSessionMessageTest`

The new class inherits no integration setup and imports no full app. The capture passes the exact seven-key literal child environment, including fictional signing secret and loopback proxies, without copying `os.environ`. It retains the existing test-package socket tripwire.

The capture verifies frozen source/capture hashes, refuses an existing first-run file, invokes one bounded subprocess and preserves actual stdout/stderr/exit. No fallback or old-launcher cleanup exists.

The selected cached imports succeeded in this captured run without site/`.pth` startup. That does not authenticate every installed dependency or establish general network containment.

**Discovery is sound for the mandated paths.** Importing the module skips its earlier `__main__` block, defines the appended class, and lets unittest load it. The repository shard source discovers `test*.py` modules and invokes their standard module unittest entry. The unchanged module has no overriding `load_tests` hook.

Direct-script execution would encounter `unittest.main()` before the appended class exists. That remains a named limit; it is not the selected command or repository discovery path, and no unrelated redesign is required.

## Exact evidence identities

| Artifact | SHA256 |
|---|---|
| Test file | `76ca45929ddc3700caf642d88feac4415bba5c5ade7d2d12aadf2593fb226fae` |
| Capture | `8299983012aaedf3ed035c46fbf3e7091592dc03354d3699c5214844cdb96437` |
| Frozen manifest | `406c1dfae69e6aac6d215daf027d9864cbc02fed5c4c4ff4d6585ac226183854` |
| First run | `e46996875951df35250c4bf5ddf9761cfc97b991644d8d3572f1950dd3ccdb13` |
| Committed maker handback | `8d4477708daa0e516665b59259554ab5d76bfccca37a4cdbd22b6041690a39f4` |
| Preserved whole maker final | `79caa0390141536cbc71ed58cc6ba061193f36625c87fa8479b8416d7c35cb12` |

## Handback and limits

Root may dispatch the different maker’s narrow D1 repair against this frozen witness. The repair and subsequent evidence require their own nonbuilder review.

This PASS provides no successful directory/HTTP authentication, future-repair acceptance, full-suite GREEN or QG/unit/landing acceptance. F1’s held full-app seam, D2’s attribution correction, Q33 and all other specific holds remain. Cost stays paused; Q22 remains retired.

**Stopped for preservation and root adjudication.**