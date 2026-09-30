*Saved by the orchestrator from maker 4718 (commit 5, the re-binding)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Summary

Commit 5 is on `claude/gh-ride-back-build-4718`, on top of `411ceb32`. Journey 1 is green again and the bound-file check passes. Nothing was pushed and no pull request was opened.

- **New local tip:** `f35b8ad47d541e9af983e3e6db7871808f86b292`
- **Tree:** `997991dfe68bc2d2c123ad857fa8a3740d098450`
- **Subject:** `test: journey 1's session-less census admits the reporter's answer route, and the named replay re-binds the file (ruling 123)`
- **Work manifest:** equal to its numstat (`diff` exit 0).
- **Trailer:** one contiguous paragraph.
- **Working tree:** clean.

## The change

**`packages/spine/tests/test_journey_1_member_reports.py`** — numstat `7 0`. The file is now 812 lines, sha256 `ce73feed64633e2e…`. This is the only hunk; no assertion changes:
```
@@ -186,6 +186,13 @@ SESSIONLESS = {
     "GET /n/{token}", "GET /healthz", "GET /openapi.json", "GET /docs",
+    #: 2026-09-30 (the ride-back ask, U-RP; maker 4718; re-bound under
+    #: ruling 123): the reporter's answer to the ride-back ask. It takes a
+    #: per-ask token and one of the words `yes`, `no` or `unsure`; it gives
+    #: a holder of a member's ids nothing — every refusal is the unknown
+    #: token's 404 bytes; it answers only a live ask on a fictional campus,
+    #: and returns only the seated thank-you.
+    "POST /n/{token}/{word}",
     "GET /docs/oauth2-redirect", "GET /redoc",
```

**`tools/stranger_sources.json`** — numstat `1 1`. It changes one line, the only content line in the diff:
```
-    "packages/spine/tests/test_journey_1_member_reports.py": "ee9e7606f33f947bbddfd7fb3f449553671c526c502436868bcde0fa94910847",
+    "packages/spine/tests/test_journey_1_member_reports.py": "ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2",
```
The other thirteen digests, `reviewed_base` and the six required ids are untouched.

The commit body quotes the refusal line, names ruling 123 and the one digest, and states the revert.

## Runs

All from WT's root with `SPINE_TEST_WORKER=4718`, sequential.

**The refusal, recorded first**, from the run at `411ceb32` (`S/4718/runs/tip/test_journey_1_member_reports.log`), at `:512`:
`AssertionError: Items in the first set but not the second: / 'POST /n/{token}/{word}' : a session-less route the census classifies was added or removed — say what it gives a holder of a member's ids`

**`check_source()`:**
- New contract, new file: `check_source: PASS — 14 files, required_ids 6`
- Old contract written over the new one in WT, run, then restored: `check_source: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- Restored contract: byte-equal to the new one (`cmp`); `check_source: PASS — 14 files, required_ids 6`

**Modules:**

| Module | Result | Exit | Wall |
|---|---|---|---|
| test_journey_1_member_reports | Ran 1 test in 21.131s, OK | 0 | 21.8 s |
| test_stranger | Ran 34 tests in 4.236s, OK | 0 | 4.3 s |
| test_suite_integrity | Ran 6 tests in 33.334s, OK | 0 | 33.5 s |
| test_living_loop | Ran 20 tests in 31.822s, OK | 0 | 32.4 s |
| test_verification.RideBack | Ran 23 tests in 140.668s, OK | 0 | 141.3 s |

`python3 -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## The register entry, drafted

Drafted for the hand to enter in `exchange/CHECKER_CHANGES.md`; I wrote nothing under `exchange/`. At this base the register's last entry is `## 8`, so the hand assigns the number against the live register.

```
## N · 2026-09-30 — journey 1's session-less census admits the ride-back ask's answer route, and the named replay re-binds the file (ruling 123; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_journey_1_member_reports.py` — `SESSIONLESS` gains one entry, `"POST /n/{token}/{word}"`, beside `"GET /n/{token}"`, with a dated `#:` note answering the assertion's own question (the route takes a per-ask token and one of the words `yes`/`no`/`unsure`; it gives a holder of a member's ids nothing — every refusal is the unknown token's 404 bytes; it answers only a live ask on a fictional campus, and returns only the seated thank-you). Nothing else in the file moves; no assertion changes (numstat `7 0`). `tools/stranger_sources.json` — the one digest for that file, `ee9e7606f33f947bbddfd7fb3f449553671c526c502436868bcde0fa94910847` → `ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2`; the other thirteen digests, `reviewed_base` and the six required ids untouched (numstat `1 1`).
- **Why:** the ride-back ask (U-RP; the founder's rulings 134–137) serves the reporter's answer at `POST /n/{token}/{word}` — witnessed by `test_verification.RideBack` from plan v3 §1.5d as Errata 1 rev. 2 replaces it (PR-151) — a new session-less route; journey 1 pins the session-less set exactly. Plan v3 §4 said no re-binding was owed; that was wrong (maker 4718's finding).
- **The refusal, recorded first:** maker 4718's run at `411ceb32` (`S/4718/runs/tip/test_journey_1_member_reports.log`), `test_journey_1_member_reports.py:512`: `AssertionError: Items in the first set but not the second: / 'POST /n/{token}/{word}' : a session-less route the census classifies was added or removed — say what it gives a holder of a member's ids`.
- **The control that shows it can fail:** with the old contract over the new file, `check_source()` → `REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`; with the new contract → `PASS — 14 files, required_ids 6`. At the new tip journey 1 → `Ran 1 test … OK`; `test_stranger` 34 OK; `test_suite_integrity` 6 OK; `test_living_loop` 20 OK; `RideBack` 23 OK.
- **Commit (the maker's branch `claude/gh-ride-back-build-4718`, maker 4718, Opus 5.5):** `f35b8ad47d541e9af983e3e6db7871808f86b292` on `411ceb326bdd67c90bc88dd189489b7ceaa9bdf2`.
- **The doors:** to be named by the hand — one ordinary door, and a second door answering NO to "does the census or the named replay accept a lie it refused before?".
- **Revert:** `git revert` of the landed commit (newest first with the landing commit that carries this entry) — reverting commit 5 alone restores the old pin and the old digest together; journey 1 is then red at `:512` on `POST /n/{token}/{word}`, exactly the refusal above, and `check_source()` passes.
- **Digest:** the next digest after the landing.
```

## Closure

- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4718` → empty.
- **Volumes:** no new volume against the saved list.
- **Processes:** none of mine alive.
- **Worktree:** clean at `f35b8ad47d541e9af983e3e6db7871808f86b292`.
- **Scratch copies** of the old and new contract are at `S/4718/stranger_sources.old.json` and `S/4718/stranger_sources.new.json`. They are outside the tree.
