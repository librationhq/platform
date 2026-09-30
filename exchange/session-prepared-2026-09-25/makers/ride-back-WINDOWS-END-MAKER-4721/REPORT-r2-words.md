*Saved by the orchestrator from maker 4721 (the pair's words-only commit; the second re-binding)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Summary

- **New tip:** `5e1e4c4fba7aca116259e7f2c5417853cdde903e`, tree `aecf8e88369b600ce633a0ccb8bade4eada6aaf4`, on `claude/gh-ride-back-windows-end-4721`, directly on `6d4a0260`. One commit, with the subject exactly as given. Nothing pushed; no pull request opened.
- **Scope:** words only. `git diff --numstat 6d4a0260 HEAD` names exactly the five paths:
  - `holds.py` 8/1
  - `test_console_holds.py` 13/1
  - `test_journey_1_member_reports.py` 18/7
  - `test_verification.py` 11/3
  - `tools/stranger_sources.json` 1/1
- **Whitespace and format checks:** `-w --numstat` shows the same counts; `--check` exit 0.
- **AST comparison** (`S/4721/astcmp.py`: docstrings neutralized; comments are never in an AST): every changed `.py` equals its `6d4a0260` AST.
  - Assert calls: `test_verification` 413 → 413, `test_console_holds` 135 → 135, journey 1 96 → 96, `holds.py` 0 → 0.
  - Can-it-fail control, the same script against `f35b8ad4`: `False; assert calls 371 -> 413`, exit 1.
- **Walls, checked against `6d4a0260`:**
  - Unchanged, each by `git diff --quiet` exit 0: the sealed set, `exchange/`, `ARCHITECTURE.md`, `ride_back.py`, `worker.py`, `api/`, and the other 13 bound files.
  - Removed lines carrying ⌁ or ⚑: 0.
  - Message: the work manifest equals the numstat (`manifest-diff=0`), and the trailer is one contiguous paragraph.
- **Departures:**
  - The comment on the silencing line is three lines, not one or two: the required content does not fit in two lines at 79 columns.
  - `console/holds.py` is a product file, but only its module docstring changed, as your item 2 asked. Its AST is equal.

## The changes

**1. `test_verification.py`**

*(a) At the `locals().update(...)` line (now `:3737`), inserted above it:*
```
# Silences RideBack's inherited test_* (bound to None): only C1–C4 run
# here. The name-comparing collection guard can't see it; a test_* defined
# ABOVE this line with a RideBack name is silently dropped (door 4720 A1).
```

*(b) W-TOK's σ line in `RideBack`'s docstring (`:3260`):*
- Old: `*σ:* the window clause dropped from the answer's live-ask filter — the expired link's `yes` is accepted; and the page's GET asks the whole `askable` — leg (a)'s page refuses.`
- New, with the old half struck and kept:
  `*σ:* ~~the window clause dropped … accepted~~ **the window read dropped from BOTH places a live ask is read — the unlocked first read (`_LIVE_TOKEN`) and `receivable` — → RED at `_dead`'s GET: the expired link's page is served; dropping either alone stays green (maker 4718, door 4720, 2026-09-30; restated in words only by maker 4721)**; and the page's GET asks the whole `askable` — leg (a)'s page refuses.`
- "Either alone stays green" is measured, not read:
  - `_LIVE_TOKEN` alone: `RideBack` "Ran 23 tests in 141.541s OK" (earlier today).
  - `receivable` alone: `RideBack` "Ran 23 tests in 143.046s OK", on a scratch tree, restored clean and removed.

`git diff -U0` of the file shows two hunks only: `@@ -3260,3 +3260,8 @@ class RideBack` and `@@ -3728,0 +3734,3 @@ class RideBackWindowsEnd`.

**2. The stale "no production caller" sentences**

`git grep` over the tests, `evals/` and `tools/` found no pin that counts callers.

- **`test_console_holds.py` `:84–89`:** the old words are kept. Appended beside them:
  > **Stale, corrected 2026-09-30 (maker 4721, words only; doors 4720 and 4722): four of the six now have a production caller — `early_not_campus` as above, and the terminal organ's (`worker.py::_terminal`) `seal_proof` (U11e, 2026-09-24) and `reterminalize` (U11i, 2026-09-24), and, from 2026-09-30, `close_unverified` for a card at `work_done` whose newest ride-back ask lapsed (U-CU). `late_not_campus` and `merge` still have none, and `resolved` is reached: the terminal organ seals it over a verified export.**
- **`test_console_holds.py` `:163–165`:** "no production caller commits `resolve_pending_proof` or `seal_proof`." is kept, followed by:
  > **Stale, corrected 2026-09-30 …: the terminal organ (`worker.py::_terminal`, U11e) commits both, over an export verified against the pinned authority, and `resolved` is reached; since 2026-09-30 it also commits `close_unverified` for a card at `work_done` whose newest ride-back ask lapsed (U-CU).**
- **`console/holds.py` `:36–38`:** "exactly ONE has a production caller … no act to fire." is kept, followed by the same four-of-six correction and "The reason this read carries no `base` is unchanged."
- **Not touched, outside your list:** the same stale claim remains at `test_console_holds.py:1107` (a method docstring) and `test_lifecycle.py:983`.

**3. `test_journey_1_member_reports.py` (a bound file)**

*(a) The `#:` note on `"POST /n/{token}/{word}"`:*
- "every refusal is the unknown token's 404 bytes" is struck. Beside it: "every refusal made with a UUID-shaped token — one naming no live ask, a spent or expired one, or a word outside the three — is the unknown token's 404 bytes, and a token that is not UUID-shaped is refused 422 by the route's type before any read".
- "returns only the seated thank-you" is struck. Beside it: "its success page carries the seated safety line, the thank-you and the mark".
- Added: "(Corrected 2026-09-30, words only, by maker 4721 — doors 4720 A4 and 4722 A4 — and re-bound again under ruling 123.)"

*(b) The prose lists:*
- Module docstring, the session-less POSTs:
  - old: "… the mail provider's callback and the email opt-out's act (…), which are not probed … for those four"
  - new: "… the mail provider's callback, the email opt-out's act (…) and, since 2026-09-30 (U-RP), the reporter's answer to the ride-back ask (`POST /n/{token}/{word}`), which are not probed … for those ~~four~~ five".
- Comment above `SESSIONLESS`:
  - "grown by the email opt-out's two (ruling 116; G-J1-b2)" gains ", and by the ride-back answer's one (2026-09-30, U-RP)";
  - "The POSTs: …" gains ", the email opt-out's act, and the reporter's answer to the ride-back ask (2026-09-30)".
- No `SESSIONLESS` entry moves.

**4. `tools/stranger_sources.json` — the only contract change**

- The journey 1 digest: `ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2` → `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`, the file's sha256 now.
- The other thirteen digests, `reviewed_base` and `required_ids` are untouched.

## The refusal and the pass

`S/4721/cs.py` calls `tools/stranger.py::check_source(root)` from WT's root.

- **The refusal, recorded first.** Run with the tip's contract (`git diff --quiet -- tools/stranger_sources.json` → 0) over the changed file. It exits 1:
  `check_source: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- **After the one digest,** exit 0, and the same at the committed tip:
  `check_source: PASS — 14 files, required_ids 6`
- The refusal line is pasted in the commit body, which also names ruling 123 and the one digest.
- **The revert** is this commit alone. Nothing goes red, since the changes are words, and the contract then binds the old bytes again (`ce73feed…` is their sha256). The revert was not run.
- **A slip, disclosed:** my first refusal run was piped to `tee`, which hid the exit status (zsh has no `PIPESTATUS`). I re-ran it without the pipe; the exit=1 above is from that run.

## Runs

All from WT's root through `S/4721/run.sh`, `SPINE_TEST_WORKER=4721`, sequential, on the committed tree:

- `RideBack` + `RideBackWindowsEnd`: "Ran 27 tests in 160.075s" OK, 27 ok, wall 160.65 s
- `test_console_holds`: Ran 25 tests in 19.982s · OK · exit 0 · wall 20.5 s
- `test_journey_1_member_reports`: Ran 1 test in 19.040s · OK · exit 0 · wall 19.6 s
- `test_stranger`: Ran 34 tests in 4.179s · OK · exit 0 · wall 4.3 s
- `test_suite_integrity`: Ran 6 tests in 33.506s · OK · exit 0 · wall 33.7 s
- `test_living_loop`: Ran 20 tests in 32.148s · OK · exit 0 · wall 32.7 s
- `python3 -B tools/archmap.py --check`: "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0

## Closure

- **Container:** `spine-intake-test-pg-4721` absent.
- **Volumes:** none of the six earlier volumes is gone, and there is no new volume at all.
- **Scratch trees:** both removed (`remove=0`) and absent from `git worktree list`.
- **WT:** clean at `5e1e4c4f`.
- **Walls:** no push, no `gh`, no stash, no network. I touched no other container or tree and wrote nothing under `exchange/`. The harness refused nothing.
- **Other trees:** records checkout C was read at `744df628`; door 4720's REPORT A3–A4, its U-CU-REPORT, door 4722's REPORT and PR-173 to PR-175 were read whole there.
- **Clock:** 12:54:58 IST, read from `date`.
- **Evidence:** under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4721/`:
  - scripts: `cs.py`, `astcmp.py`, `sigma.py` (TOK2);
  - `runs/cs-refused.log`, `runs/cs-pass.log`, `runs/astcmp.log`;
  - `runs/words/`, `runs/sigma/TOK2-alone.{diff,log}`;
  - `stranger_sources.{old,new}.json`, `msg-c4.txt`.
