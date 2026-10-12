*Saved verbatim by the orchestrating hand from worker 5079's round-2 SubagentHandback message (DOOR-EM1-a round 2, the ordinary door over EM-1's round-2 delta 50385f18f..a947eb415; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:12 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5079, round 2: the ordinary door over EM-1's round-2 delta `50385f18f..a947eb415` on `claude/em1-recut-5072`

## Opening, measured
- **Who I am.** Door 5079, worker 5079. Report-only. I built none of this delta. For item 5 I read door 5078's report only at its advisories A1 to A8 (lines 145–176), because the item asks me to compare against its words. I did not read door 5077's report, except as the maker and the register quote it. I spawned no agents. I did no git fetch or push, ran no `gh`, and called no provider.
- **Clock** (`date`, IST): started Mon Oct 12 06:51:09 (the brief expected after 06:55; this is what my clock read); closed 07:09:47.
- **State at start:**
  - W HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`, as expected. Porcelain, ignored entries included: `!! web/node_modules/` only.
  - `git log --oneline 50385f18f..a947eb415` lists nine commits, `e125285c3` to `a947eb415`.
  - `diff --numstat`: register 56/0, `console_api.py` 5/1, `test_overlay_release.py` 182/1, `Holds.test.tsx` 22/1, `Holds.tsx` 20/7.
  - Containers named 5079: `0`.
  - My leftovers under `<S>/5079/`: round-1 scripts and logs only (`run.py`, `sig.py`, `contend.py`, `logs/`, `tmp/`, tree listings). No export.
- **Read whole:** the maker's round-2 report.
- **The export.**
  - `git -C W archive … a947eb415 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf` (exit 0).
  - Walled names in the listing: `0`.
  - Made a scratch git repo with one commit (as `door5079@example.edu`). Its `ls-tree -r HEAD` is `cmp`-equal to `git -C W ls-tree -r a947eb415` minus the walls (1,768 entries).
  - `npm ci` exit 0.
- **How it ran.** Every test ran through `<S>/5079/run.py`: cwd is the export; env `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5079 PYTHONPATH=<export>`; `python3 -P -m unittest`; Python 3.14.3. Every sabotage ran through `<S>/5079/sig.py`. It does an exact replace, asserting the snippet occurs once; runs the witness; restores the HEAD blob. Every sabotage below printed `restored; cmp exits [0…] porcelain lines 0`.
- **Product untouched by round 2.** `git diff --quiet 50385f18f a947eb415 -- packages/spine/triage packages/spine/pii.py packages/spine/console packages/spine/store db` exit 0. `console_api.py`'s six changed lines are all inside the route's docstring.

## 1. A2: W-L1, the card-lock witness
- **At the tip, three runs, single test id:**
  - `Ran 1 test in 18.528s` OK;
  - `Ran 1 test in 21.930s` OK;
  - `Ran 1 test in 18.144s` OK.
  - It was green a fourth time inside the whole-module run (item 8).
- **Under `FOR UPDATE` dropped** (my D2: `"AND card_id = %s FOR UPDATE"` → `"AND card_id = %s"`): RED. `test_overlay_release.py", line 1066` / `AssertionError: False is not true : the confirmation committed while the attempt held its read of the hold`, `Ran 1 test in 17.898s` `FAILED (failures=1)`.
  - The maker cites `:1065`. They measured on a working file, and their report says the committed W-B1 lines sit one line lower. The message is identical.
- **It is deterministic.**
  - A's pause is a `threading.Event` (`read`, then `go.wait(60)`). B's state is read from `pg_stat_activity.wait_event_type` under a 30 s bound. The only `time.sleep(0.01)` is the poll interval, and no result depends on it.
  - The observer, `self.conn`, is opened `autocommit=True` by `handoff_fixture` (`case.conn = psycopg.connect(db_util.DSN, autocommit=True)`). So each poll is its own transaction and reads a fresh activity snapshot, never a cached one.
  - With the lock, B cannot finish before `go` is set, so the loop must see `Lock` or fail loudly with "bound reached".
  - Without the lock, A holds only `AccessShare` locks. B is never in a `Lock` wait, and B finishes; the loop exits with `blocked=False` and the "committed while…" message.
  - L3 orders by `staging_seq` (`0096…sql:96`, `bigserial`, assigned at insert).
- **The wrapper touches no product path.**
  - `_Seam.cursor()` wraps the cursor; `transaction()` and everything else pass through `__getattr__` to the real connection.
  - The pause triggers on the first `SELECT overlay FROM spine.cards`, which is the act's lock read; `assert_session_tenant`'s statement comes before it.
  - B's `confirm_handoff` uses an unwrapped connection.
  - `release.py` is byte-equal to round 1.
- **Against my `contend.py`.** The interleaving is the same: A pauses right after its tenant-scoped locking read, and B runs the confirmation. The results agree: with the lock, B waits and the order is attempt then confirmation; without it, B commits during A's stale read.
  - W-L1 is the better instrument. It observes the lock wait in the database rather than inferring it from a 2 s sleep and thread liveness, as mine did.
  - It also asserts the order by `staging_seq`, which my staged-literal list could not show.

## 2. A3: W-B1, the act's own belts, called directly
- **The witness reads as briefed:**
  - B1: `actor_ref="  "` raises `ValueError` containing "nobody's attempt";
  - B2: reason `"​"` raises `ValueError` equal to `ATTEMPT_WITHOUT_REASON`;
  - B3: the overlay is still `engaged`, and `_attempts_staged(card) == 0`.
- **Name belt removed** (my a-act-belt): RED, `line 1106` / `AssertionError: ValueError not raised`, `Ran 1 test in 18.716s` `FAILED`.
- **Reason belt removed** (my a-act-reason-belt): RED, `line 1111` / `AssertionError: ValueError not raised`, `Ran 1 test in 19.074s` `FAILED`.
- **Green** in the whole-module run (item 8).
- Both round-1 GREENs are now cured.

## 3. A4 / 5077's A4: I4b-live
- `refuses("I4b-live", "".join(("+1","212","555","4242")))` sits after I4, while the hold is live. The after-I7 I4b is kept.
- **E.164 branch removed from `pii.py`** (my c-e164): RED. `line 935 … line 924, in refuses` / `AssertionError: 200 != 422 : I4b-live`, `Ran 1 test in 18.467s` `FAILED`.
  - The maker cites `:930`/`:919`. They measured at `00164e167`, before `12aa1bebd` and `a435fa7a9` added five lines to the class docstring above.
- **The third assertion is now load-bearing, driven.** My seal-then-refuse-plus sabotage moves the person-data belt to after the act, for a reason holding `+` only. RED at I4b-live's third assertion: `line 935 … line 926, in refuses` / `AssertionError: 2 != 1 : I4b-live`.
  - After I7 that assertion could not fail, because the act refuses with 409 first. While the hold is live, a seal-then-refuse defect stages, and the count catches it.
  - The general seal-then-refuse (every reason) reds one leg earlier, at I4's same assertion: `line 931 … line 926` / `2 != 1 : I4`. So I4b-live's count is the only one that bites on a defect specific to E.164.

## 4. A6 / 5077's A2: leg 12 runs the text alone first
- **New shape:** one beat on the ratified campus with the fake in the seam and the text alone. Then a FIXTURE check that the episode is `manual_required`, then `cutc_store(path, other) == ([], {})` (`:474`). Then the web card, a second beat, and the unchanged control.
- **The ceiling sabotage, my own construction.** In `handoff.py`'s pass-1b loop, when `fake is not None` and no card on the campus is at `contact_attempted`, a row `('accepted')` is written into the fake's `calls` table for the texted card. That is "sends a texted card only when NO other eligible card shares its beat". On the seed campus `fake` is `None`, so only leg 12 is affected.
  - **New leg:** RED, `line 474` / `AssertionError: Tuples differ: ([], {'accepted': 1}) != ([], {})`, `Ran 1 test in 20.823s` `FAILED`.
  - **Old leg** (`50385f18f`'s `test_overlay_release.py` laid in place, sha256 `65ad95a7ee0d9a22`, then restored and `cmp`'d): **GREEN**, `Ran 1 test in 21.187s` / `OK`.
- This confirms the maker's measurement. The new leg closes 5077's ceiling.

## 5. The words
- **W-1** (`Holds.tsx` `:403-408`) reads exactly door 5078's A1 example (`DOOR-EM1-design-5078.md:150`): "If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed."
  - Its first two sentences ("This person reported by text. This panel shows no number for them, and nothing on this console can call or text them.") are unchanged. The diff touches only the third sentence's literals, so 5078's A2 scope ("this panel", "this console") holds.
  - The old words are kept struck in a dated comment.
- **W-7** is split at its semicolon: "…anyone was reached. The emergency hold stays until…". The only change is `;` → `.` and the case of "the" → "The"; no word changed.
- **H-1** pins both whole texts.
  - One W-1 word reverted (`what you tried` → `what was tried`): RED at `Holds.test.tsx:558:37`, `1 failed | 32 passed`.
  - W-7 re-joined at `;`: RED at `:564:37`.
- **H-2** asserts `queryAllByText('DRAFT, not locked')` has length 1, and contains W-2's first sentence. With the mark gated `{smsOnly && !releasable && (`: RED at `:590:49` `expected [] to have a length of 1 but got +0`, `1 failed | 32 passed`.
- **The names-ceiling sentence** sits in the route's ceiling paragraph (`console_api.py`, after `:1175`). It says the guard knows `email` and `phone` only, so a name in the reason is sealed, and that no guard is added (ruling 236). Words only; I find it true (`pii.py:170-182`).
- **The header comment is true.** `:102-106` replaces "in its own comment" with "in a comment that names it". Three comments mark the eight sentences: `:390` (W-2, W-1), `:442` (W-3 to W-7), `:458` (W-8).

## 6. The partition, re-derived
- `<S>/5079/shards.py` imports `evals.statespec_shards` read-only (`discover`, `partition(mods, 6)`, `check_complete`; never `main()`).
- **The tip:** `modules 154 widths [26, 26, 26, 26, 25, 25] check_complete []`.
- **Main's `packages/spine/tests`** (archived from `a2eed0dfb`, `SPINE_TESTS_ROOT`): the same.
- `shard lists equal: True`. `test_overlay_release` is in shard 5. EM-1 adds no module.

## 7. Ruling 123's condition 1 for 32b
I read E's hunk once more against the tip's product, sentence by sentence:
- "the web surface's render, or a named human's recorded attempt on a texted card, moves an overlay past it":
  - `git grep` of overlay writers in `packages db` outside the tests finds only `app.py:502-504` (the web render), `release.py:172-174` (the attempt) and `release.py:65-67`;
  - the engine writes back the unchanged value under a CAS (`route/apply.py:398-407`);
  - `overlay_contact_attempted` has no performer outside the statespec.
- "the handoff moves only from `contact_attempted`": `release.py:65-67`.
- "since PR-79 the render route refuses every report that is not from the web": `app.py:444` `if source_channel != MEMBER_WEB_CHANNEL:` → 409.
- "this journey does not walk the attempt, and ③'s card keeps `engaged` here": ③ is `nadia_card`, asserted `("received", "engaged")` at `:459`. The journey's only mention of the route is the docstring (`:108`).
- The missing items (retry ladder, ten lanes, SEC-5) match the ledger row `CAPABILITY_LEDGER.md:227`. That row still lists "the SMS deflection seal"; moving it is the hand's.
- The journeys map's "SMS: dead end" stands at `evidence/maps/journeys-2026-09-24.md:98`.
- Main → tip: the syntax tree with docstrings neutralised is equal (`True`); `assert*` calls 96 → 96; numstat 21/10.
- The contract holds the digest I computed. Journey 1 ran green on this base in round 1 (`Ran 1 test in 74.418s`) and again in round 2 (item 8).

**I sign journey 1's bytes at `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105` on this base** (`packages/spine/tests/test_journey_1_member_reports.py`, `shasum -a 256` of the `a947eb415` export; the file is unchanged by round 2).

## 8. Modules, once each, one per call

| module | result | wall |
|---|---|---|
| `test_overlay_release` (`-v`) | `Ran 16 tests in 60.693s` OK; all 16 lines `ok`, including W-B1, W-L1, W-I1, W-E1 and W1 | 61.6 s |
| `test_human_act_actor` | `Ran 10 tests in 20.138s` OK | 20.8 s |
| `test_journey_1_member_reports` | `Ran 1 test in 24.032s` OK | 24.9 s |
| `test_console_route_guard` | `Ran 9 tests in 0.030s` OK | 0.7 s |
| `test_pii` | `Ran 18 tests in 19.563s` OK | 19.8 s |
| `test_suite_integrity` | `Ran 6 tests in 40.510s` OK | 40.8 s |

- **Web:** `npm --prefix <export>/web test` exit 0: `Test Files 11 passed (11)`, `Tests 373 passed (373)`, 31.99 s.
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard** over `git diff --unified=0 50385f18f a947eb415`: `files 5 added lines 285 non_fictional_pii hits [] | shape-only lines 0 | joined []`.

## 9. Close
- **W:** HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`; porcelain, ignored entries included, `!! web/node_modules/` only. Unchanged.
- **Docker:** containers named 5079 `0`; volumes `0`.
- **Deleted:** the export (`<S>/5079/x`), `tip2.tar`, and the extracted main tests.
- **What remains, only under `<S>/5079/`:** scripts, logs, tree listings, `overlay-r1.py`, `j1-main.py`, `r2.diff`, and the shard JSON files.
- **Slips:**
  - `npm ci` read the npm registry, as the brief directs.
  - The removed-belt W-B1 sabotages, the seal-then-refuse sabotages and W-L1's D2 run each wrote rows into my own test database, which the class cleanup destroyed with the container (count 0).

## BLOCKING
**None.**

## Advisory
- **A1. The landing message carries what round 2 did not change.**
  - EM-2 is still not on main, so landing EM-1 first departs from door 4801's A1. It is an ordering call, as 5077 and I said.
  - None of the twelve maker commits carries a `Landing-Basis` trailer (three from round 1, nine from round 2). `check_landing` reads every commit in the range, so the landing must supply the basis. I did not run it.
  - The partition is now re-derived, and equal to main's (item 6).
- **A2. Door 4801's A3, A6 and A7 stand unchanged.** Round 2 did not take them, as the maker and the register note say:
  - the attempt before any beat is unwitnessed;
  - `sms_only`'s twin is unpinned, and its ponytail names no upgrade path;
  - W-9 names no case.
- **A3. W-B1's B3 can fail only on a belt that raises after the act's transaction commits.** Under either belt-removed sabotage, B1 or B2 reds first, and a raise inside the transaction rolls back. This is not a defect. Read B3 as a guard against post-commit ordering, not as a third witness of the belts.

## Could not verify
- CI shard walls and timings: all figures are local, on Python 3.14.3.
- `check_landing`.
- Ruling 64(b) and 123 conditions 2 to 5 (door 5077's ground).
- Ruling 147's design judgment on the reworded W-1 and W-7 and their face (door 5078's).
- A real send for a texted card through `accept`. My leg-12 sabotage writes a call row into the fake's store, as the maker's did. A real send needs a prepared attempt and a permit, which the guard never grants a texted card.
- W-L1 under concurrency other than the one interleaving it pins: no race search.

SAFE
