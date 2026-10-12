*Saved verbatim by the orchestrating hand from worker 5066's round-3 SubagentHandback message (DOOR-WIRE-c round 3, the ruling-64(b) and schema door over the wire's round 6, ed2893051..b4c8e5891; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5066, round 3: ruling-64(b) and schema door over round 6 of the Twilio wire, `ed2893051..b4c8e5891`

*Door 5066 (Opus 5.5). This report changes nothing. I built none of this unit. Clock (`date`, IST): began 07:03:40 and closed 07:11:16, Mon 2026-10-12.*

**Answer:** round 6 weakens no existing check, skips none, and adds no bypass to any checker. Nothing blocks.
- **The removals are not loosenings.** Each of the three removed assertions is replaced by a stricter one or by an equal one.
- **No product logic changed.** `app.py` and `sms.py` have identical code once docstrings and comments are set aside.
- **0129 is untouched.**
- **My sabotages all go red.** R5g, X6, R5c and a new rolled-back-but-unclosed leak (Y8c) all go red on the new witnesses.

## Measured state

| | opening | close |
|---|---|---|
| W HEAD | `b4c8e58910828ee21618519234c50f133ee7ab51` | the same |
| W branch | `claude/wire-twilio-4979` | — |
| W porcelain | 0 | 0, and no `__pycache__` under `--ignored` |
| H porcelain (`main` `a2eed0dfb`) | 5 | 5; I wrote nothing in H |
| containers named 5066 | 0 | 0 |
| `env \| grep -c '^TWILIO_'` | 0 | 0 |

- **The delta:** `git log ed2893051..b4c8e5891` lists 7 commits. Numstat:
  - `CHECKER_CHANGES.md` 17/0
  - `app.py` 15/1
  - `sms.py` 8/1
  - `test_health_seam.py` 4/0
  - `test_twilio_wire.py` 91/45
  - That is 5 files, +135/−47, as the brief says.
- **No migration changed:** `git diff ed2893051..b4c8e5891 -- db/ | wc -l` read 0.
- **Export:**
  - Made with `git archive -o … b4c8e5891 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env' ':!**/.env'` (exit 0), then `tar -xf` (exit 0). There was no pipe.
  - It holds 1757 files, which equals `ls-tree` filtered of walled names. A `find` for walled names found 0.
  - It is deleted at close (`ls`: No such file or directory).
  - My logs are in `<session scratchpad>/5066/r3/`.
- **Environment:** Python 3.14.3 (CI uses 3.12, so this is not the same oracle). psycopg 3.3.4. PostgreSQL 18.6.

## 1. Assertion multisets

Counts use my `ast_assert.py` (under `python3 -I`), `ed2893051` against `b4c8e5891`.

- **`test_twilio_wire`:** tests 36 → 36, calls **113 → 116**, helpers 4 → 4, markers 0 → 0.
  - Removed:
    - `assertEqual(self._idle_in_transaction(), 0)`
    - `assertEqual(self._idle_in_transaction(), 0, 'the refused claim left its connection open')`
    - `assertIn(said, ([(200, 'taken'), (409, None)], [(200, self.api.SMS_UNRECORDED_REPLY), (200, 'taken')]))`
  - Added:
    - `assertEqual(self._idle_settles(), 0, 'a backend was idle in its transaction before')`
    - `assertEqual(len(opened), 1, 'the claim opened no connection')`
    - `assertTrue(opened[0].closed, 'the refused claim left its connection open')`
    - `assertEqual(self._idle_settles(), 0, 'a backend stayed idle in its transaction for 2 s after the claim connection closed')`
    - `self.fail(f'a 200 carried no TwiML message: {said}')`
    - `assertEqual(said, [(200, 'taken'), (200, self.api.SMS_UNRECORDED_REPLY)])`
  - Both lists match 33e word for word.
- **`test_health_seam`:** tests 32 → 32, calls 88 → 88, markers 0. The legs go from 10 to **11**, adding "the webhook URL blank" (the other three placed) → `refusing`. All 11 subtests ran in my X4 run.
- **Is any removal a loosening? No.**
  - **The lock-timeout witness:** it no longer accepts `(409, None)`. It compares in a fixed order, not a sorted one, and catches a bare 200 by name. That is stricter.
  - **The refused claim:** the old immediate idle count is replaced by the connection's own `closed` and a polled count. `closed` is the stronger tooth.
    - My **Y8c**, a refused claim rolled back but never closed, leaves its backend `idle`, not "idle in transaction". The old count could not see it.
    - The new witness goes red on it: `AssertionError: False is not true : the refused claim left its connection open`.
    - The spy's `opened` list keeps a reference to the connection, so garbage collection cannot close it and fake a pass.
- **What `_idle_settles` admits:**
  - It returns non-zero only if some backend in the database is still idle in a transaction after polling for 2 s (`time.sleep(0.05)` per step).
  - It passes any backend that settles within 2 s. With `closed` already proven, that window holds no leak.
  - On correct bytes it can go red only if a closed connection's backend takes more than 2 s to exit (door 5065 measured about 0.031 s), or if some other backend in the same database stays idle in a transaction that long.
  - That is possible on a starved host, but I cannot establish a rate (A1). The race the door saw is gone from the primary tooth, because reading `closed` does not wait on the server.
  - The assertion `len(opened) == 1` pins the claim to `psycopg.AsyncConnection.connect`. Changing that API would turn it red, which is strict, not loose.

## 2. The controlled lock-timeout witness, from the bypass vantage
- **Order:**
  - Copy 2 waits for `in_route`, which `held_route` sets on its first call, after copy 1's claim INSERT has run and before it commits.
  - Copy 1 waits for `second_answered`, which copy 2 sets in a `finally`. Both waits time out after 10 s.
  - So copy 2 meets `lock_timeout=100` on every run.
  - The expected outcome is exact: `[(200, 'taken'), (200, SMS_UNRECORDED_REPLY)]`, then `len(calls) == 1`.
- **Re-driven on the export** (one module per run, restored, `cmp` 0 each time):

| id | sabotage | result |
|---|---|---|
| R5g | a bare 200 with an empty body on the path where no claim can be taken | RED: `AssertionError: a 200 carried no TwiML message: [(200, 'taken'), (200, None)]` (it now fails by name rather than with round 2's `TypeError`); the refused-claim witness gives `ParseError` |
| X6 | any psycopg error after connect runs the route (`taken = True`) | RED ×2: `Lists differ: [(200[14 chars]00, 'taken')] != [(200[14 chars]00, 'If this is an emergency…')]`; the refused claim got the route's reply |
| R5c | the same path runs the route, then answers the unrecorded reply | RED ×2: `2 != 1 : both copies reached the route`; `1 != 0 : the route ran` |
| Y8c | a refused claim rolled back, never closed | RED: `False is not true : the refused claim left its connection open` |

- **Nothing processes a message twice on the shipped code.** Under the controlled order the unmodified module passes, which includes `len(calls) == 1` (`Ran 36 tests in 29.912s` / `OK`).
- **The pause lives in the test, and no product seam was added.**
  - `held_route` and the two `asyncio.Event`s are test-local.
  - An AST comparison of `app.py` and `sms.py` at `ed2893051` and `b4c8e5891`, with docstrings set aside, prints `code equal … True` for both.
  - The one code-adjacent change is the rewritten comment at the catch that fails closed.

## 3. My round-2 A1 and A7, as taken
- **A1, the three "503" sentences.**
  - In the `_claim_inbound` docstring, the two "503"s stay as written and a dated correction follows at once: "*Corrected 2026-10-12, round 6 … the guard answers 200 TwiML carrying the app's `SMS_UNRECORDED_REPLY` and runs nothing; the provider does not retry a 200…*".
  - The comment at the fail-closed catch is rewritten in place ("the guard answers the unrecorded reply (200 TwiML) and runs nothing").
  - So the sentences are corrected by an appended correction, not replaced. The stale words still stand first (A2).
- **A7, true.** 33e gives the maker's X4 form as `if not inbound_guarded(): return "guarded" if os.environ.get(ACCOUNT_SID_ENV, "").strip() else "unconfigured"`. I drove that exact form against the 11 legs. It reddens two:
  - `leg='the token blank'`: `'guarded' != 'unconfigured'`
  - `leg='the token absent, the rest placed'`: the same
  - My own form reddens only the token-absent leg. 33e's explanation is correct: the sid is placed on the token-blank leg too.

## 4. 0129
- **Unchanged over the delta:** `git diff -- db/` is empty.
- **The anchors**, by the test's own expression (`strip_comments` over `MIGRATIONS`): **129 files, 107 ALWAYS, 65 RLS**, the same as round 2.
- `test_migrations`: `Ran 10 tests in 0.452s` / `OK`. `test_schema_immutability`: `Ran 5 tests in 18.996s` / `OK`.
- I did not re-drive the 46 schema vectors. The migration bytes are unchanged since my round-2 drive, which reproduced round 1 exactly.

## 5. Entry 33e
- **A pure tail append.** The hunk is `@@ -822,3 +822,20 @@`, with 0 deleted lines. The first 822 lines hash `f49728ca9db33573`, the same as the whole file at `ed2893051`.
- **My verdict is quoted at the right lines** of `wire/DOOR-WIRE-c-r4-5066.md` (163 lines):
  - line 7: "**Answer:** rounds 4 and 5 weaken no existing check, skip none, and add no bypass to any checker.";
  - line 127: `**None.**`;
  - line 163: `SAFE`.
- **Door 5065's quotes are right too:** in `DOOR-WIRE-a-r4-5065.md` (180 lines), line 135 opens "**B1. A witness this round adds goes red on correct product code…**", and line 180 is `REFUSED`.
- **The J1 note is present.** It says the two byte-equal `SMS_UNRECORDED_REPLY` definitions merge with no conflict marker, so the hand drops this branch's copy at integration. 33d had already recorded the byte equality; my round 2 measured it at sha256 `bfc1a21e27d6eafb`.
- **No digest line yet.** Like 33 through 33d, 33e carries none; that is the hand's to add (my round-2 A6).

## 6. Modules, once each from the export

All runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5066 PYTHONPATH=<export> python3 -P -m unittest …`, one per call, every one `OK`:
- `test_twilio_wire`: 36 in 29.912s
- `test_health_seam`: 32 in 22.470s
- `test_migrations`: 10 in 0.452s
- `test_schema_immutability`: 5 in 18.996s
- `test_suite_integrity`: 6 in 40.786s

Before the runs, `app.py` and `sms.py` `cmp`-equal `git show b4c8e5891:` (0, 0).

- **Map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data:** `pii.non_fictional_pii` over the added lines:
  - round 6: `added lines: 135 per-line hits: 0 joined kinds: []`
  - unit since `a2eed0dfb`: `2335 … 0 … []`

## BLOCKING

**None.**

## Advisory

- **A1. `_idle_settles` can still go red on correct code, though only on a severely starved host.**
  - The 2 s poll returns non-zero if any backend in the test database stays idle in a transaction that long. On correct bytes that needs a closed connection's backend to go unscheduled for 2 s (door 5065 measured about 0.031 s).
  - The primary tooth, `opened[0].closed`, has no race. If CI ever shows the 2 s message alone while `closed` passed, read it as host load, not as a leak.
  - Whether that ever happens at load 26–28 is door 5065's judgement on the race; I did not measure a rate.
- **A2. In `_claim_inbound`'s docstring, the two "503"s still come first.**
  - The correction is appended, which suits the append-only spirit, but the paragraph in bold still reads "the guard answers 503 so the message may come again" before the correction does.
  - This is wording only, and the correction sits directly beneath it.
- **A3. Carried from earlier rounds, unchanged and disclosed in the docstrings:**
  - the window when the claim cannot connect, and the lost-commit ceiling: a message recorded but never claimed, so a later replay is processed again;
  - the one case where "nothing was saved" is untrue (round-2 A2).
  - Each is now named in the code. The upgrade, writing the claim in the route's own transaction, is the hand's to schedule.

## Could not verify
- **The race rate:** how often `_idle_settles` would go red on correct code under load 26–28. I ran each module once at an unmeasured load.
- **Twilio's real behaviour:** double delivery, retries, and whether it delivers a reply carried on a non-2xx. No provider call was allowed.
- **The composed J1 + wire tree:** the duplicate constant and J1's real 503 through the guard. Not built or run.
- **The ruled harness:** `db/apply_harness.py` was not run (0129 is unchanged).
- **Doctrine:** no end-to-end module was run under any sabotage.
- **Modules outside the brief's list:** not run by me this round. The maker's greens for them remain the maker's claim.
- **CI:** Python 3.12.

SAFE
