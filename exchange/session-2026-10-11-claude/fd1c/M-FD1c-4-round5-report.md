*Saved verbatim by the orchestrating hand from worker 4937's fifth SubagentHandback message, round 5 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:35 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `725724341` over `e6606a2b3`, tree clean, numstat 37/39 on the test module only, `_admitting` gone, one `setUp`, not pushed.*

# MAKER 4937, round 5: one setUp raises the damper's admission limit for every test

**Commit:** `725724341d552216cee82083384b4cffb44880e0`, one commit over `e6606a2b3`, local and not pushed. Tree clean (0 porcelain lines), 4937 container count 0, 13:34 IST.
**Numstat:** test_fd1c_native_gate.py 37/39. No other file changed, and archmap needed no regeneration.

**The setUp hunk** (on `NativeFrontDoor`, which has no base class beyond `unittest.TestCase` and had no setUp before):
```python
    def setUp(self):
        # Door 4942 r4 A2: … each test raises it for itself and no answer
        # depends on the order the others ran in. Tests that mean to queue
        # still patch it lower inside.
        super().setUp()
        from unittest import mock

        from packages.spine.intake import damper
        admitting = mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1000})
        admitting.start()
        self.addCleanup(admitting.stop)
```

**AST check:**
- The legacy test's `ast.dump` equals `410cb41a0`'s: `True`.
- Base: 31 functions, 0 changed.
- Assertions: 226 → 226. Removed `{}`, added `{}`.
- `_admitting()` call sites: 8 → 0. That is seven in my tests plus the legacy wrapper. `_admitting` is removed and `setUp` added.
- The two base tests that patch the limit inline are untouched.

**Order runs** (scratch runner, each run alone):

| order | result | window before the legacy test |
|---|---|---|
| default | `Ran 25 tests in 54.393s` / `OK` | `landed 22 + backlog 0 of bare cap 20` |
| reversed | `Ran 25 tests in 52.720s` / `OK` | `landed 0 + backlog 0` |
| the eight unpatched tests last | `Ran 25 tests in 53.611s` / `OK` | `landed 13 + backlog 0` |

**Sabotage S9** (setUp patch made a no-op), whole module: `FAIL: test_web_authority_stopped_legacy_reports_still_land`, `AssertionError: Tuples differ: (200, 'queued') != (200, 'admitted')`, `Ran 25 tests in 52.974s` / `FAILED (failures=1)`. Restored; `cmp` 0.

**Modules on HEAD, each run alone:**
- test_fd1c_native_gate: `Ran 25 tests in 53.484s` / `OK`
- test_journey_1_member_reports: `Ran 1 test in 20.588s` / `OK`; the file still hashes `fb3aea824dd8ecfc`
- test_api: `Ran 23 tests in 37.884s` / `OK`
- test_suite_integrity: `Ran 6 tests in 38.013s` / `OK`
- archmap: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

**Slip:** the first reversed and eight-last runs went out in one tool block and may have overlapped on the container. I re-ran each alone; only the solo results are shown above.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3 revert --no-edit 725724341d552216cee82083384b4cffb44880e0`

725724341d552216cee82083384b4cffb44880e0
