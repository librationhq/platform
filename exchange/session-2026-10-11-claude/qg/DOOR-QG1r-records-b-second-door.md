*Saved verbatim by the orchestrating hand from worker 4985's SubagentHandback message (DOOR-QG1r-records-b, ruling 123's second door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4985, ruling 123's second door, on `claude/qg1r-code-4883` at `b3d9bf33b`. Ran 15:15–15:20 IST (`date`), local Python 3.14.3, not CI's 3.12.

**Per-file comparison**
- `e3d5fe508` touches only `tools/stranger_sources.json` (+2 −2). The blob moves from `df37ab70…` to `90b2bb99…`.
  - `90b2bb99…` is the same blob as the doored `REGISTER-POSTIMAGE.json` at `b6b0eef4f`; sha256 `74d8b039…`.
- I compared `test_journey_1_member_reports.py` and `test_journey_3_recipient_guided.py` at `e3d5fe508` against each earlier tip. `git diff --quiet` exits 0 at every one:
  - `b6b0eef4f`, judged by door 4900 (ordinary) and door 4902;
  - `09b93092b`, door 4903 (delta);
  - `1a1cbd007`, door 4913 (ordinary);
  - `d466a9d4b`, which no door judged, but the two journeys are untouched since `1a1cbd007`;
  - `b3d9bf33b`.
- Against main, the same diff exits 1, as it should.
- The instrument code is identical to main (exit 0): `tools/stranger.py`, `stranger_capture.py` and `test_stranger.py`.

**Index**
- It has 14 entries at main, at `e3d5fe508` and at `b3d9bf33b`.
- No key appears twice: I parsed it with `object_pairs_hook` to catch duplicates.
- Each digest equals its blob's sha256, 14 of 14.
- The key set, the 6 `required_ids` and `reviewed_base` are unchanged.
- The bound files this branch changes are exactly the two journeys. So there is one new digest for each changed file.

**Enumeration** (`ast.unparse` multiset of `assert*`/`fail*` calls, main against `e3d5fe508`)
- **Journey 1: 96 → 101 calls.** Textually 2 leave and 7 arrive.
  - The 2 that leave are `assertEqual(with_words, {queue})` and `assertEqual(with_ids, {queue, notices})`. Each becomes `== set()` over the same census-derived sessionless GETs, which is a narrower check, not a lost one.
  - The 7 that arrive: an anonymous notices 401, the two `set()` checks, whoami 200 plus its tenant, and send-posture 200 plus `sends_open`.
  - There is also a `qg_refusal_matrix` call, which is not itself an assert call. It ends with the cookies cleared (`test_session.py:105`).
- **Journey 3: 55 → 57 calls.** Textually 1 leaves and 3 arrive.
  - The one that leaves differs only in its message; with messages stripped, nothing is lost.
  - The real gain is two anonymous notices 401s; the third "arrival" is that same message-only change.
- These counts match door 4901's (96→101 and 55→57) and door 4902's removed/added counts (2/7 and 1/3).

**Revert drives** (in a sparse scratch clone; the walled paths were never checked out)
- **Control at `b3d9bf33b`:** `Ran 34 tests in 4.859s` / `OK`.
- **Lone `revert e3d5fe508`:** the index returns to `df37ab70…`. Result: `FAILED (errors=44)`, and all 44 read `source differs from reviewed contract: …test_journey_1_member_reports.py`.
- **`revert e3d5fe508^..b3d9bf33b`:** the index returns to `df37ab70…` and the tree equals `d466a9d4b` (empty diff). Result: `FAILED (errors=44)`, the same 44.
- **The entry's own revert line** (`b3d9bf33b:exchange/CHECKER_CHANGES.md:781`) reverts the whole unit, `1624cb220^..<entry commit>`. That is 21 reverts. `git diff --quiet a2eed0dfb HEAD` exits 0, the index is `df37ab70…`, and the result is `Ran 34 tests in 6.351s` / `OK`.

## BLOCKING
**None.**

## Advisory
- **A1. The brief's premise does not match the entry, and the maker's revert line does not hold.**
  - `e3d5fe508^..b3d9bf33b` comes from the maker's handback (`M-QG1r-entry-rebindings-report.md:48`), not from the register entry.
  - It leaves the oracle red exactly as the lone revert does, so the handback's "never revert `e3d5fe508` alone" distinguishes nothing.
  - The entry's own whole-unit line is correct, and I drove it to green.
  - Fails safe. The digest and the landing message should quote the entry, never the handback.
- **A2. The earlier doors' A1 still stands.** Journey 1 imports its matrix from `test_session.py`, which the index does not bind.

## The second door's answer
Every byte this re-binding binds was judged by a door: the bound index is the blob doors 4900 and 4902 saw, and the two journeys are byte-identical to those doors' subject. The instrument's code, coverage set and required ids are unchanged, and no check is lost in substance. Does it bind unreviewed bytes, or weaken the instrument?

NO

## Could not verify
- CI's Python 3.12.
- The full oracle, and runs of journeys 1 and 3 (the brief did not name them).
- The ordinary and 64(b) doors on the records round itself (`e3d5fe508`, `22e94a80d`, `b3d9bf33b`). Ruling 235 says they are owed; none is on record.

**End state:** the subject has 0 porcelain lines and HEAD is still `b3d9bf33b`. 0 containers for 4985. Scratch deleted. I opened no walled path.

SAFE
