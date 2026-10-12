*Saved verbatim by the orchestrating hand from worker 5029's round-3 SubagentHandback message (DOOR-AC16-b round 3, the ruling-64(b) door over maker 5007's round-3 delta c1e878570..1c3d0ca53; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:49 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5029 · round 3 · the ruling-64(b) bypass vantage over AC-16 (`c1e878570..1c3d0ca53`, maker 5007) · report

**Verdict: SAFE.** Round 3 removes no assertion. It adds four and changes only docstrings and comments outside the test module, and all three cures it claims hold when driven:
- Each of the four routing seals now has a witness: deleting any one turns F11 red.
- 0129 carries no count over a moving population.
- The queue-route test stays green when the route requires a session. It no longer pins the unauthenticated 200.

## State, measured first
- **At the resume** (`date`: Mon Oct 12 05:35:23 IST):
  - W's HEAD was `1c3d0ca5349f66084d7912b9e52446d8f1149262`, and `status --porcelain --ignored` printed 0 lines.
  - `docker ps -a --format '{{.Names}}' | grep -c 5029` printed `0`.
  - My export and scratch survived.
  - `diff -rq` against a fresh extraction of my tar showed one file different, `packages/spine/route/apply.py`. That was my own seal-2 deletion, not yet restored when the session limit struck. The seal-2 run itself had finished: its log ends `Ran 1 test in 52.238s` · `FAILED (failures=1)`.
  - I restored the file. `cmp` against `git show 1c3d0ca53:…` gave 0, and `diff -rq` then printed nothing.
- **Where I stopped at about 02:30:** item 1 was complete. Item 2 was half done: seals 1 and 2 were driven. I continued from seal 3.
- **First half of the session** (started 02:26:33 IST):
  - Same W tip, porcelain 0, six commits, matching the brief.
  - Round-3 numstat: 0129 `+7 −3`, register `+8 −0`, `apply.py` `+14 −0`, `test_reporter_shield.py` `+38 −2`.
  - The export came from `git archive 1c3d0ca53` with the walled pathspecs excluded; grepping its listing for walled paths printed `0`.
- **At close** (05:46:38 IST):
  - W unchanged: HEAD `1c3d0ca53`, `--porcelain --ignored` 0 lines.
  - H's porcelain unchanged from the session start.
  - The export equalled a fresh extraction (`diff -rq` → 0) and was then deleted.
  - Containers: see A4. One leftover container of mine was found and removed; the count is now `0`.

## 1. Assertion multiset, `c1e878570` → `1c3d0ca53`, over `test_reporter_shield.py`
My script `ms.py` (run under `python3 -I -B`) counted `assert` statements and calls whose callee begins `assert`, `fail` or `skip`, and compared them by `ast.unparse`.

- **Totals:** `assertion nodes before: 115 after: 119 | tests before: 34 after: 34`. No test was removed or added.
- **Removed: 0.**
- **Added: 4.**
  - In F11: `assertEqual(excepted.get('shield_judged'), 'implicating', 'the no-owner refusal sealed no determination')`.
  - In F11: `assertEqual(placement.get('shield_judged'), 'not_judged', 'the placement left no record that nothing was judged')`.
  - In F11: `assertEqual(self._shield(report), 'default')`.
  - In the queue-route test: `assertEqual(self.queue_login, 200, 'the seat did not sign in')`.
- **The two `−` lines:**
  - F11's docstring line ending `not_judged`. No behaviour changes."""`, which was extended to say what "every" means.
  - `served = TestClient(app).get("/api/console/queue")`, which became `client = TestClient(app)`, a sign-in as `dean-rivera`, then `served = client.get(...)`.
  - Neither is an assertion. Nothing was loosened.
- **`test_migrations.py` is untouched this round.** Its blob is `ddaf7c6d405c1094dadac504c243bdf2e954d19a` at both `c1e878570` and `1c3d0ca53`, and `git log c1e878570..1c3d0ca53 -- packages/spine/tests/test_migrations.py` lists 0 commits.

## 2. My round-2 A1: every routing seal is witnessed now
In the export I deleted one `"shield_judged": _judged(implicating),` line at a time with `seal.py`, then ran only `ElevationAtRouteTest.test_F11_…`. After each run I restored the file; `cmp` gave 0 every time.

| seal | line | red |
|---|---|---|
| elevated refusal | `:654` | `AssertionError: None != 'no_determination'` · `Ran 1 test in 40.872s` · `FAILED (failures=1)` |
| success | `:704` | `AssertionError: None != 'not_judged'` · `Ran 1 test in 52.238s` · `FAILED (failures=1)` |
| no-owner `routing_exception` | `:718` | `AssertionError: None != 'implicating' : the no-owner refusal sealed no determination` · `Ran 1 test in 24.186s` · `FAILED (failures=1)` |
| `override` placement | `:780` | `AssertionError: None != 'not_judged' : the placement left no record that nothing was judged` · `Ran 1 test in 26.962s` · `FAILED (failures=1)` |

- The maker's two quoted reds reproduce verbatim.
- All four fail by assertion, not by `KeyError`.
- **F11's name ("every_ROUTE_seal…") is now true.**

## 3. My round-2 A2: 0129's header
- **The header is comments only, and it now gives the command instead of a number:** `git log --all --format= --name-only --diff-filter=A -- 'db/migrations/0129_*' | sort -u`.
- **What the command prints now: 14 names, `distinct=14`.** `0129_the_hardener_names_its_catalogs.sql` has appeared since round 2's 13. The population moved again, which proves the cure right.
- **No count remains in the file.** `grep -n -i -E 'TWELVE|THIRTEEN|\b[0-9]+ distinct'` on the file printed nothing.
- **The executable SQL is unchanged.** Under the test's own `strip_comments`, the file compared with both `c1e878570` and `1d9f9611c` (where 0129 was added) gives `whitespace-normalised equal True`. The comment-stripped file still carries `ALWAYS 1 RLS 0`.

## 4. My round-2 A3: the queue-route test, and the sandbox password
**The open door is no longer pinned. I drove this rather than read it.**
- I put QUEUE-AUTH-1's cure into the export: `console_queue` gained `Depends(require_operator)` (`qauth.py`).
- An unsigned probe then got `unsigned GET /api/console/queue under the gated route: 401`, so the gate was real.
- `ShieldTracesTest` under that gate: `Ran 10 tests in 22.344s` · `OK`.
- So the cure will not turn this test red. The session cookie is `path="/"` and is `secure` only on https (`api/session.py:623-626`), so the TestClient's cookie jar carries it to the queue read.
- `app.py` was restored and `cmp` gave 0.

**The sandbox password in the throwaway server log is not a leak:**
- **Why it is there.** The login verifies the password in SQL (`password_hash = crypt(input, password_hash)`, per `api/session.py`'s login docstring). Under `log_statement = 'all'` the password is therefore a bound parameter in the class's server log.
- **The log scan ignores it.** Its identifiers are only the two seeded reporter refs and the two report texts.
- **The person-data guard ignores it.** `non_fictional_pii` looks for email and phone shapes only.
- **It is neither person-data nor a secret.** It is 0092's published fictional sandbox credential, and 0129 itself seeds it in plaintext.
- **Nothing persists or is printed.** The container is removed by `stop_db` (`docker rm -f -v`). On a leak the test prints only counts and `stmt[:120]`, never the parameter detail.
- A pre-existing design point outside the unit is A3 below.

## 5. My round-2 A5 and A6

**A5: `commit_action`'s dated note (`apply.py:189-202`) is true, and it names its cure as a separate unit.**
- `apply.py` changed in docstrings only: `code (docstrings stripped) equal c1e878570 vs 1c3d0ca53: True`.
- Its facts check out:
  - `with conn.transaction():` sits at `:616` (`route_card`) and `:783` (`override`).
  - The organ quote "there is no transaction open here — the organs own theirs" is at `worker.py:1731-1732`.
  - The autocommit connections were verified in round 2 (`worker.py:394`, `api/app.py:151`, `api/console_api.py:352`); none of those files is in the unit.
  - The routing organs call in from that wrapper (`worker.py:611`, `:1810`).
- It closes: "The cure — open the outer transaction only when the caller's connection is idle — is a separate unit, not taken here."

**A6: the round-3 note.**
- It is a dated paragraph after entry 32's correction, +8/−0. It states that it is not a new entry, which is correct: the only landed checker the unit changes is still `test_migrations`.
- **Its revert list matches.** The note's list (this note's commit, then `70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18`, then the correction's `c1e878570` plus its eighteen) equals `git log --format=%h a2eed0dfb..1c3d0ca53` newest first. My comparison printed `note+correction composite == derived (25)`, with `rev-list --count` 25 and 0 merges. The five-sha span appears verbatim once in the register.
- **Its quoted door verdicts match the saved reports:**
  - `grep -cF` on `DOOR-AC16-b-r2-5029.md` and `DOOR-AC16-a-r2-5028.md` found each quoted sentence once.
  - All four earlier door reports contain `**None.**`.
  - The round-1 reports end in `SAFE`.

## 6. Runs on the export, `SPINE_TEST_WORKER=5029`, one per call

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 34 tests in 241.437s` · `OK` |
| `test_route` | `Ran 29 tests in 89.307s` · `OK` |
| `test_migrations` | `Ran 10 tests in 0.462s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 44.925s` · `OK` |

**What `test_reporter_shield` printed:**
- **Trace rows:** 19 PASS, 5 FINDING, 8 N/A, 0 FAIL.
- **Log and query scan:** `AC-16 LOG + QUERY SCAN · 7 captured lines · 724 logged statements · 4 identifiers · log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.
- **Seeded harness:** `retro-elevation 100/100 · non-elevation 100/100`.
- **Abstaining journey:** `walk route=triage_review · ratified organ {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []} · card active · shield default`.

**Other checks:**
- **`archmap --check`:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exited 0. Its root comes from `__file__`, so it read the export.
- **Person-data guard** (`non_fictional_pii` over every added line of `git diff -U0`, walled pathspecs excluded):
  - `c1e878570..1c3d0ca53`: 67 lines scanned (numstat sum 67) · 0 lines hit · kinds `[]`.
  - `a2eed0dfb..1c3d0ca53`: 2124 lines scanned (numstat sum 2124) · 0 lines hit · kinds `[]`.
- **Containers:** 0 at close, after A4's removal. **Export:** deleted.

## BLOCKING
**None.**
- No assertion was removed or loosened (115 → 119; removed 0).
- `test_migrations` has the same blob as before.
- `apply.py` changed in docstrings only, and 0129 in comments only (its SQL is whitespace-equal).
- Every round-3 cure holds when driven.

## Advisory
- **A1. Two of the four seal reds carry no message sentence.** The success-branch and elevated-branch deletions fail as `None != 'not_judged'` and `None != 'no_determination'`; those two round-2 assertions inside `seal()` have no message. They fail correctly, as assertions; this is cosmetic.
- **A2. 0129's header still carries line citations.** `0116:50` and `0127:455`/`:496` can rot, but they point at migrations frozen up to 0128 on `main`; they are not counts over a population. No action needed.
- **A3. Pre-existing design, outside the unit: the console login checks the password in SQL** (`crypt(input, password_hash)`).
  - Any deployment that enables statement logging records every plaintext password as a bound parameter.
  - Round 3's sign-in inside the logging leg made this visible. The sandbox credential is fictional and published, so the test is harmless.
  - The login docstring names the T1 SSO cutover as where the password path dissolves. Worth a docket line beside QUEUE-AUTH-1; not this unit's to cure.
- **A4. Disclosure: a leftover container of mine.**
  - At close, `docker ps -a … | grep -c 5029` printed `1`: `spine-intake-test-pg-5029`, "Up About a minute", created 05:45:17 IST, port `10530` (5501 + 5029). No process tied to 5029 was alive (`ps aux | grep 5029`: none).
  - It carries my worker id, so I removed it with `docker rm -f -v spine-intake-test-pg-5029` (rm=0). The count is now `0`.
  - By timing it was born at the end of my `test_route` run. Which module leaves it is not established. `test_route.py` is not in the unit. In round 2 a later `start_db` in my sequence would have masked it.
- **A5. Carried open, outside this round's list, as the maker says:**
  - round-2 A4 (`HOMES` trusts a home statement whole; `dek_registry` matches any statement that names it);
  - round-2 A6 (the correction, and now the note, sit as paragraphs, not headed entries; that is consistent with the note's own statement that the module is unlanded);
  - round-2 A7 (the plain `assert` in `_no_owner_card`);
  - door 5028's A4, A5 and A6.
- **A6. My departures, disclosed.**
  - The unsigned-queue probe (`qprobe.py`, my own script importing the export's code) ran under `python3 -P -B`, not `-I`, because `-I` hides the user site-packages where `fastapi` lives (`ModuleNotFoundError: No module named 'fastapi'` under `-I`).
  - There was no `cd` in any chain, and no variable named `path`.

## Could not verify
- **Whole-unit `git revert` under git's three-way merge.** Not run, because it writes a repository. I did not re-run my round-2 `git apply -R` scratch reversal over the 25 commits; the maker reports it clean (a claim).
- **Modules outside my four:** `test_access_matrix`, `test_schema_immutability`, `test_console`, `test_api`, the journeys and the full oracle. The maker reports runs for some of them; those are claims.
- **CI's Python 3.12.** I ran Python 3.14 only.
- **Which module left A4's container.** Not established.
- **The sealed 8×2×2.** It is walled, and I did not open it.

SAFE
