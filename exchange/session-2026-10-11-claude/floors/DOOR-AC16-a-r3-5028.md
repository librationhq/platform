*Saved verbatim by the orchestrating hand from worker 5028's round-3 SubagentHandback message (DOOR-AC16-a round 3, the ordinary door over maker 5007's round-3 delta c1e878570..1c3d0ca53; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:38 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5028 · AC-16 round 3 (`c1e878570..1c3d0ca53`, maker 5007), ordinary door · report

## State, measured first

### Opening, 02:22:57 IST
- **W:** HEAD `1c3d0ca5349f66084d7912b9e52446d8f1149262`. Porcelain 0 lines, `--ignored` 0 lines. `.pyc` 0, `__pycache__` 0.
- **Containers:** none named 5028. Others listed and untouched: 5005, 5079, 5001, 5081, 5080, 4979, 4976, 5041, 5040, 5025, 1019, 732.
- **Scratch:** none of mine.

### Resume, 05:35:33 IST (after the session limit)
- **W:** same HEAD. Porcelain 0, `--ignored` 0. `.pyc` 0, `__pycache__` 0. Files newer than my pre-run marker (02:28:40): 0. So nothing needed removing.
- **Containers named 5028:** 0. No leftover.
- **The export survived intact:**
  - `diff -rq` against a fresh extract of `tip.tar` → exit 0.
  - `apply.py`, `test_reporter_shield.py`, `0129` and `CHECKER_CHANGES.md` are each `cmp`-equal to `git show 1c3d0ca53:<f>`.
  - The export has no `__pycache__`.
- **The run in flight had finished before the cut.** `test_reporter_shield`'s log is complete (written 02:32:28): `Ran 34 tests in 220.809s` · `OK`.

**What was done before the cut, and what was left.**
- Done: items 1–5, and item 6's `test_reporter_shield`.
- I continued from item 6: `test_console`, `archmap`, the person-data guard, and the close.

### Closing, 05:36:56 IST
- **W:** HEAD unchanged. Porcelain 0, `--ignored` 0. `.pyc` 0. Files newer than the marker: 0.
- **Containers named 5028:** `0`.
- **Export and scratch:** deleted.
- **H:** porcelain is the same five entries it had at session start.

### The delta
- `git log c1e878570..1c3d0ca53`: six commits, no merges.
- Numstat: `0129 +7/−3`, `CHECKER_CHANGES +8/−0`, `apply.py +14/−0`, `test_reporter_shield.py +38/−2`.
- All nine files' sha256/16 at the tip match the maker's table. The unit's numstat sum is `+2124 −16`.

## 1. F11's two new assertions

Each deletion was made in my export, then restored and checked `cmp`-equal to the tip.

| deletion | result |
|---|---|
| no-owner `routing_exception` seal (`apply.py:718`) | `FAIL: test_F11_every_ROUTE_seal_says_what_was_JUDGED_not_judged_included` · `AssertionError: None != 'implicating' : the no-owner refusal sealed no determination` · `Ran 1 test in 40.988s` · `FAILED (failures=1)` |
| `override`'s placement seal (`:780`) | same test · `AssertionError: None != 'not_judged' : the placement left no record that nothing was judged` · `Ran 1 test in 42.103s` · `FAILED (failures=1)` |
| restored | F11 `Ran 1 test in 38.889s` · `OK` |

- **The `.get` change works:** both reds fail by the assertion's own sentence, not by a KeyError.
- **"Every" now means the four seals.** F11 already drove the success branch and the elevated refusal. It now also drives:
  - the no-owner refusal, through `_no_owner_card`'s real walk;
  - a human placement on a card no U-step judged (`not_judged`, with the report staying `default`).
- **The docstring names all four.** So F11's name and its "every" now match the four sealing sites in `apply.py` (`:654`, `:704`, `:718`, `:780`).

## 2. 0129's header

- **The command, run read-only on W today:** `git log --all --format= --name-only --diff-filter=A -- 'db/migrations/0129_*' | sort -u` prints **14** distinct names. That is up from 13 at my round 2; `0129_the_hardener_names_its_catalogs.sql` is new. So the count did move, as the header now says.
- **No number remains.** The sentence reads "how many is a moving count that depends on the machine, so it is given as its command, never as a number". `grep -i -E "twelve|thirteen|fourteen|distinct 0129"` on the file → exit 1.
- **The anchors are unchanged.** Re-counted with `test_migrations`' own `strip_comments` and regex: 129 files, ALWAYS `107` (0129 alone `1`), RLS `64` (0129 alone `0`).

## 3. The queue-route test

**It now signs in first.**
- The drive signs in as `dean-rivera` (`test_reporter_shield.py:756-763`) before `client.get("/api/console/queue")`.
- The test opens with `assertEqual(self.queue_login, 200, …)`.
- It then keeps `assertEqual(status, 200)` and `assertEqual(served, self.queue_page, …)`, which compares the route against `read_queue`.
- That is the only queue-route read in the module (grep). Nothing pins an unauthenticated 200 any more.
- My W run is green, so the equality is still measured.
- The traces print 19 PASS, 8 N/A and 5 FINDING (counted from the printed table).

**The disclosed side effect, measured.** I ran a throwaway worker-5028 probe with `ALTER SYSTEM SET log_statement = 'all'` and a TestClient login as `dean-rivera`: `login: 200`. One server-log line carries the sandbox password, as a bound parameter: `DETAIL: Parameters: $1 = '<tenant>', $2 = 'dean-rivera', $3 …`. Login verifies it in SQL, `crypt(%s, o.password_hash)` at `session.py:683`.
- **Not a leak to the scan.** `_query_leaks` flags only records that carry one of its 4 identifiers (the 2 reporter refs and the 2 report texts), and the password is none of them.
- **Not caught by the person-data guard.** It classifies emails and phones, and it reads source lines, not logs.
- **It does not matter here.**
  - The value is 0092's documented fictional sandbox password (`0092:77`), already in 44 migration and test lines.
  - The container is destroyed at teardown.
  - The only side remark: `session.py:634`'s "the plaintext never leaves this request" is not true of a database configured with statement logging. That predates this unit and is outside it.

## 4. `commit_action`'s note (`apply.py:186-202`)

The note is true as a dated note. Each claim checks out:
- **Production callers are autocommit:**
  - `worker.py:394` `psycopg.connect(dsn, autocommit=True)`;
  - `api/app.py:151`;
  - `api/console_api.py:352`.
- **The beat opens no transaction:** its quoted words sit at `worker.py:1731` ("there is no transaction open here — the organs own theirs").
- **The routing organs open none:** neither `_understand` nor `_route_ratified` contains `conn.transaction()` (awk over each function's span printed nothing).
- **The cure** (open the outer transaction only when the connection is idle) is named as a separate unit and not taken.
- **Words only:** the 14 added lines are all docstring.

## 5. The round-3 note under entry 32

`CHECKER_CHANGES.md` +8/−0, appended after the correction. It carries:
- **Both reds**, verbatim. They match the maker's report and my reds above, apart from timings.
- **Every changed assertion, before and after:**
  - F11's three new assertions.
  - The queue-route test's new login assertion.
  - The two older queue-route assertions, unchanged in text.
- **The revert, extended:** this note's own commit, then `git revert 70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18`, then the correction's own commit and its eighteen.
- **Doors owed:** 5028 and 5029, each by message.

The note quotes door verdicts with paths, and I checked each against the files saved in H:
- `DOOR-AC16-a-r2-5028.md` contains "Verdict: **SAFE**.", has blocking "**None.**" at `:176`, and closes `SAFE` at `:203`.
- `DOOR-AC16-b-r2-5029.md` contains its quoted sentence once.
- Round-1 `DOOR-AC16-a-5028.md` closes `SAFE` at `:278`, followed only by a trailing blank line; its blocking "**None.**" is at `:234`.
- Round-1 `DOOR-AC16-b-5029.md` closes `SAFE` at `:208`.

## 6. Runs on W, the guard, the close

Each was run with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5028 PYTHONPATH=W python3 -P -m unittest …`, one per shell call.

**`test_reporter_shield`:** `Ran 34 tests in 220.809s` · `OK`. It printed:
- `AC-16 SEEDED HARNESS · seed=160016 · chains=4 … retro-elevation 100/100 · non-elevation 100/100`
- `AC-16 LOG + QUERY SCAN · 7 captured lines · 724 logged statements · 4 identifiers · log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`
- `AC-16 ABSTAINING JOURNEY · walk route=triage_review · ratified organ {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []} · card active · shield default`

**`test_console`:** `Ran 54 tests in 24.913s` · `OK`.

**`archmap`:** `PYTHONDONTWRITEBYTECODE=1 python3 -P W/tools/archmap.py --check` → `byte-equal to regeneration`, exit 0.

**Person-data guard** (`non_fictional_pii` over every added line):
- `c1e878570..1c3d0ca53`: 67 lines scanned (= 7 + 8 + 14 + 38), 0 hit, kinds `[]`.
- `a2eed0dfb..1c3d0ca53`: 2124 lines scanned (= the numstat sum), 0 hit, kinds `[]`.

**Bytecode:** neither module launches a python subprocess. W shows 0 `.pyc` files and 0 files newer than the marker, so nothing needed removing.

## BLOCKING

**None.**

## Advisory

- **A1. The `HOMES` ceiling is unchanged.** My round-2 A3 (and 5029's A4) still stands: a home statement is trusted whole, and `spine.dek_registry` counts as home for any statement that names it. The maker names it as left open.
- **A2. Still open from earlier rounds.** These are named by the maker as not in this round's list:
  - round-2 A4: `shield_judged`'s value travels through X-1's export channel;
  - round-2 A6: the queue answers with no session — QUEUE-AUTH-1 now owns the session question, and the test no longer pins it;
  - round-1 A5: elevation stops machine drafting for the card, which belongs beside F-1.
- **A3. The sign-in password lands in a statement-logging server's log** (item 3). This is the documented fictional sandbox value, in a throwaway container. No action is needed for the unit. Worth knowing for any deployment that enables `log_statement`.

## Could not verify

- CI's Python 3.12. Every run here was Python 3.14.
- Modules outside this round's two, at this tip. My round 2 ran 19 modules green at `c1e878570`. Round 3 changed only test code, docstrings, comments and the register.
- Whether the extended whole-unit `git revert` merges cleanly under git's three-way revert. I ran no revert this round.
- Door 5029's round-3 findings.

SAFE

