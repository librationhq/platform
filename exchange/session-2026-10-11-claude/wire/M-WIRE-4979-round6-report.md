*Saved verbatim by the orchestrating hand from worker 4979's round-6 SubagentHandback message (M-WIRE round 6 on claude/wire-twilio-4979, ed2893051..b4c8e5891; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:51 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4979, round 6: all nine items are committed at tip `b4c8e5891`. The witness that raced is now deterministic, and five whole-module repeats passed.

**State:**
- At start (06:37 IST, 2026-10-12): HEAD `ed28930510b285965ee1024512ecf836f94740cf`, tree clean, no container named 4979. I read both door reports whole first.
- At close (06:49): HEAD `b4c8e58910828ee21618519234c50f133ee7ab51`, tree clean, containers 0, `env | grep -c '^TWILIO_'` gives 0.
- No push, no fetch, no `gh`, no provider call. I wrote nothing outside the worktree and my scratch directory.
- My closing `python3 -c` person-data scan wrote 3 `.pyc` files into the worktree (06:49); I removed them, and 0 remain.

**Item 1, B1 (`e7cc851b8`, +33/−7):** the refused-claim witness now checks the claim connection itself, not a racing database count.
- A spy on `psycopg.AsyncConnection.connect` records the connection the claim opens.
- The witness asserts that connection's own `closed`. The idle-backend count is polled to a 2 s deadline before and after, with plain messages.
- Red, with the connection held open in a scratch copy of the product (a reference kept): `AssertionError: False is not true : the refused claim left its connection open`.
- Five whole-module repeats at `ab773268a`, all `Ran 36 tests` / `OK`: 33.061 s, 30.350 s, 33.913 s, 28.345 s, 28.753 s.
- **Those repeats ran at load 14.9–18.3, below the door's 26–28.** They show the witness green; they do not reproduce the door's 1-in-9 rate. The race is closed by construction: reading `closed` does not wait on the database backend.

**Item 2, the 503 words (`cdb8a5443`, +8/−1):**
- In `app.py`'s docstring I kept "(503, below)" and "the guard answers 503 so the message may come again" as written, and appended a dated correction sentence: the guard answers 200 TwiML, the provider does not retry a 200, and the message comes again only if the texter resends.
- The code comment at the fail-closed catch I rewrote in place.

**Item 3 (`c59126901`, +7):** a dated docstring sentence beside the failed-connect window names the lost-commit ceiling: a claim COMMIT lost after the route's own commit leaves the message recorded and unclaimed, and every later replay is processed. Entry 33e corrects 33c's "Both halves were wrong" to "only 'unrecorded' was wrong".

**Item 4 (`c9b5b57f0`, +8/−1):** the guard's docstring now says what it answers when no claim can be taken, and names in one dated sentence the case where "nothing was saved" is untrue: under a lock or statement timeout, the second of two simultaneous copies gets the reply while the first copy's report is saved. No word of the reply changed.

**Item 5 (`500b46e0e`, +4):** I read first that `wire_state` (`sms.py:149`) and the guard (`:447`) both strip the URL. I then added the leg "the webhook URL blank" (the other three placed), expecting `refusing`; the legs go from 10 to 11.
- Green on the current code. Red with `wire_state` reading the URL unstripped: `'twilio' != 'refusing'`.

**Item 6 (`ab773268a`, +58/−38):** the lock-timeout witness now controls its own order.
- Copy 2 is sent only once copy 1 is inside the route (its claim row taken and uncommitted). Copy 1 answers only after copy 2 has been answered. So copy 2 meets the lock timeout on every run.
- The expected outcome is exactly `[(200, 'taken'), (200, SMS_UNRECORDED_REPLY)]` with the route run once. `(409, None)` is no longer accepted.
- A 200 with no TwiML message fails by name before any sorting.
- No product seam was needed; the pause lives in the test's stub route.
- Red under door 5066's bare 200: `a 200 carried no TwiML message: [(200, 'taken'), (200, None)]`. Red under X6: `Lists differ`.

**Items 7–9, entry 33e (`b4c8e5891`, +17)** points back to 33 through 33d, which are unedited. It carries:
- both verdicts quoted with paths and line numbers: 5065 B1 at line 135 and "REFUSED" at line 180; 5066 at line 7, "**None.**" at line 127 and "SAFE" at line 163;
- B1's cure, its red and the five repeats;
- the word corrections;
- the 33c corrections, including my exact X4 form. It was `return "guarded" if os.environ.get(ACCOUNT_SID_ENV, "").strip() else "unconfigured"`; because the token-blank leg also has the sid placed, my form reddens two legs where door 5066's reddens one;
- every changed assertion before and after;
- the reds and greens;
- the J1 note: the two byte-equal `SMS_UNRECORDED_REPLY` definitions merge with no conflict marker, so the hand must drop the duplicate at integration;
- the doors owed and the revert order.

**Changed assertions (`test_twilio_wire`, tests 36 → 36, calls 113 → 116).** Removed:
- `assertEqual(self._idle_in_transaction(), 0)`
- `assertEqual(self._idle_in_transaction(), 0, 'the refused claim left its connection open')`
- `assertIn(said, ([(200, 'taken'), (409, None)], [(200, self.api.SMS_UNRECORDED_REPLY), (200, 'taken')]))`

Added:
- `assertEqual(self._idle_settles(), 0, 'a backend was idle in its transaction before')`
- `assertEqual(len(opened), 1, 'the claim opened no connection')`
- `assertTrue(opened[0].closed, 'the refused claim left its connection open')`
- `assertEqual(self._idle_settles(), 0, 'a backend stayed idle in its transaction for 2 s after the claim connection closed')`
- `self.fail(f'a 200 carried no TwiML message: {said}')`
- `assertEqual(said, [(200, 'taken'), (200, self.api.SMS_UNRECORDED_REPLY)])`

`test_health_seam`'s assertion call is unchanged (88 → 88); only the legs grow.

**Runs at `ab773268a`, after the last code commit, each once, `SPINE_TEST_WORKER=4979`, all OK:** test_twilio_wire ×5 (the repeats above), test_health_seam 32, test_sms_inbound 13, test_api 23, test_suite_integrity 6, test_fictional_register 13.

At `b4c8e5891`: `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` is byte-equal. Over all 2335 added lines since `a2eed0dfb`: person-data 0 hits; credential shapes all 0 (AC+32 hex, SK+32 hex, bare 32-hex, a whole magic number).

**Files changed in round 6 (numstat / sha256-16 / lines):**

| file | numstat | sha256-16 | lines |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | 17/0 | 926ec874dfc399d4 | 841 |
| api/app.py | 15/1 | 99c1e4d0f193a977 | 1798 |
| notify/sms.py | 8/1 | e041915c7922c219 | 529 |
| tests/test_health_seam.py | 4/0 | 83af3283caac7437 | 979 |
| tests/test_twilio_wire.py | 91/45 | c85c59e91c23ad86 | 1349 |

Round 6 total: 5 files, +135/−47.

**Not done, and why:**
- I changed no word of the reply; it is J1's, byte-equal.
- I did not run modules outside your list.
- I did not reproduce the door's race rate; the load was lower, as said above.
- Door 5065 re-reads first, then 5066.

**Revert, newest first:**
- Round 6: `git -C <repo> revert --no-edit b4c8e5891 ab773268a 500b46e0e c9b5b57f0 c59126901 cdb8a5443 e7cc851b8`
- Then rounds 5 and earlier: `ed2893051 58400e2e8 ac76d2109 d3ea9ba71 0999dd47f 07252d9ab 661bbbe5c 4953cfd48 4b370d8f8 5624206fd c942de956 77a4255d1 9244b0838 3ef541e7b acc0c7504 967cc1d0a 21fa5b648 409156ce1 f9b458706 344339864 611412197 18ecb89e9 8a9e82d95 f2d5021b5 2963f36c8 89066cf16 6c26b87c4 0d1f76585 e119a8e93 8865b5466 f96ea15d1 97013d074 7f1259982`

b4c8e58910828ee21618519234c50f133ee7ab51
