*Saved verbatim by the orchestrating hand from worker 5007's round-3 SubagentHandback message (M-AC16 round 3 on doors 5028 r2 and 5029 r2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:20 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5007 · AC-16 round 3 · report

**All five round-3 items are built, in six local commits on `claude/ac16-shield-5007`.** The tip is `1c3d0ca53`. Not pushed, nothing fetched. Clock read from `date`: started 02:00 IST, finished 02:19 IST, 2026-10-12.

## State at the start

Measured at 02:00 IST:
- HEAD was `c1e8785701cd91bb24c792127451667e735280a6`.
- `git status --porcelain --ignored`: 0 lines.
- `*.pyc` files: 0. `__pycache__` directories: 0.
- Containers named 5007: 0.

W was clean, as door 5028 left it. I read both round-2 door reports whole: 5028 A1–A6 and 5029 A1–A7. Both say SAFE with no blocking findings.

## The six commits

| sha | item | what changed |
|---|---|---|
| `cc3a8fd18` | (1) | **F11 now witnesses all four routing seals.** One new assertion: the no-owner `routing_exception`, walked through `_no_owner_card`, seals `shield_judged: "implicating"`. Another: a human's placement of a card no U-step judged seals `"not_judged"` (fork F-1's record), and the report stays `default`. F11's docstring now says which four seals "every" means. |
| `83d659d01` | (1b) | The two new assertions read the key with `.get` instead of `["…"]`, so a deleted seal fails with the assertion's own sentence instead of a KeyError. No predicate changes. |
| `4c40647e1` | (2) | **0129 header, comment only.** "names TWELVE distinct 0129 files" is replaced by the command that produces the count (`git log --all --format= --name-only --diff-filter=A -- 'db/migrations/0129_*' \| sort -u`). The comment now says the landed number is the hand's to assign at integration, and 0129 is provisional until then. Comment-stripped, the file still has 1 ALWAYS statement and 0 RLS. |
| `555c36bea` | (3) | **The queue-route test now reads as a signed-in seat.** The drive signs in as `dean-rivera` before `GET /api/console/queue`, and the test first asserts the login's 200. Its claim, that the route serves exactly what `read_queue` reads, stands without pinning the unauthenticated 200 that QUEUE-AUTH-1 owns. This changes an assertion in a module that has not landed, so there is no register entry; the note says so. |
| `70eaabe31` | (4) | **A dated note in `commit_action`'s docstring.** `route_card`'s and `override`'s outer transaction narrow the documented lock promise for a caller already inside a transaction. This is latent: every production caller is autocommit, the beat opens no transaction around its organs, and the two routing organs call in with none open. The cure (open the transaction only when the connection is idle) is named as a separate unit. Words only. |
| `1c3d0ca53` | (5) | **The round-3 note**, appended after entry 32's correction (+8 / −0). It quotes the round-1 and round-2 door verdicts with their paths, both round-3 reds verbatim, and every changed assertion before and after. It extends the whole-unit revert to cover round 3 and lists the doors owed: re-checks by 5028 and 5029, by message. |

## The reds, each seal deleted in turn (file restored after each, "restored: clean")

- **No-owner `routing_exception`'s `shield_judged` deleted:** `FAIL: test_F11_every_ROUTE_seal_says_what_was_JUDGED_not_judged_included` · `AssertionError: None != 'implicating' : the no-owner refusal sealed no determination` · `Ran 1 test in 33.567s` · `FAILED (failures=1)`. Before `83d659d01` the same deletion gave `FAILED (errors=1)`, a KeyError.
- **The placement's `shield_judged` deleted:** same test · `AssertionError: None != 'not_judged' : the placement left no record that nothing was judged` · `Ran 1 test in 35.293s` · `FAILED (failures=1)`.
- Green after: F11 `Ran 1 test in 37.413s` · `OK`.

## Changed assertions (all in the unlanded `test_reporter_shield.py`)

**F11.**
- Before: no assertion on the no-owner refusal or on a placement.
- After:
  - `self.assertEqual(excepted.get("shield_judged"), "implicating", …)`
  - `self.assertEqual(placement.get("shield_judged"), "not_judged", …)`
  - `self.assertEqual(self._shield(report), "default")`

**The queue-route test.**
- Before: the read was an unsigned `TestClient(app).get(...)`, followed by `assertEqual(status, 200)` and `assertEqual(served, self.queue_page, …)`.
- After: the read is signed in, and `self.assertEqual(self.queue_login, 200, "the seat did not sign in")` comes first. The two older assertions are unchanged in text.

## Files, `a2eed0dfb..1c3d0ca53`

25 commits. Each row gives lines added/removed, then the sha256 first 16 hex.

| file | lines | sha256/16 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | +9 / −4 | `e76266bff0b746be` |
| `db/migrations/0129_the_shield_officer_and_the_named_backup.sql` | +119 / −0 | `f7a4d7fafa496c26` |
| `exchange/CHECKER_CHANGES.md` | +28 / −0 | `244b8f0116d04d4e` |
| `packages/spine/api/console_api.py` | +4 / −2 | `e0ea1bd87098b6a2` |
| `packages/spine/route/apply.py` | +170 / −5 | `406bc26556182590` |
| `packages/spine/tests/test_migrations.py` | +15 / −1 | `e210c219e0e21e00` |
| `packages/spine/tests/test_reporter_shield.py` | +1768 / −0 | `c97b35952f074f66` |
| `packages/spine/walk.py` | +6 / −2 | `400ca1bae738a5b3` |
| `packages/spine/worker.py` | +5 / −2 | `f0331a4658c5891d` |

Round 3 alone (`c1e878570..1c3d0ca53`):
- 0129: +7 / −3
- the register: +8 / −0
- `apply.py`: +14 / −0 (docstring only)
- `test_reporter_shield.py`: +38 / −2

No existing landed checker changed this round: `test_migrations.py` is untouched since `7415d1631`.

## Module runs (worker 5007, one per shell call)

Run at `70eaabe31` unless noted; the only later commit, `1c3d0ca53`, is records-only.

| module | result | time |
|---|---|---|
| `test_reporter_shield` | `Ran 34 tests in 339.213s` · `OK` | real 340.11 |
| `test_route` | `Ran 29 tests in 98.094s` · `OK` | real 98.47 |
| `test_access_matrix` | `Ran 6 tests in 55.367s` · `OK` | real 55.60 |
| `test_console` | `Ran 54 tests in 34.469s` · `OK` | real 34.83 |
| `test_migrations` | `Ran 10 tests in 0.573s` · `OK` | real 0.69 |
| `test_suite_integrity`, at `1c3d0ca53` | `Ran 6 tests in 45.125s` · `OK` | real 45.39 |
| `test_fictional_register`, at `1c3d0ca53` | `Ran 13 tests in 15.862s` · `OK` | real 16.05 |

What the shield module printed:
- **Traces:** 19 PASS, 8 N/A, 5 FINDING, 0 FAIL.
- **Seeded harness:** seed 160016, four chains, retro-elevation 100/100, non-elevation 100/100. The 200 walks took 91.8 s.
- **Log and query scan:** 7 captured lines; 724 logged statements; identifiers at home in 60; log hits 0; leaks 0 beside the one control statement.
- **Abstaining journey:** walk `triage_review`; the ratified organ routed 1 and drafted 0, with no failures; card `active`, shield `default`.

**Other checks:**
- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check`: "byte-equal to regeneration", exit 0.
- **Person-data guard** (`non_fictional_pii` over every added line):
  - `a2eed0dfb..HEAD`: 2124 lines, 0 hit, kinds `[]`.
  - `c1e878570..HEAD`: 67 lines, 0 hit, kinds `[]`.
- **The whole-unit revert, checked in scratch without writing the repository:** all 25 commits' diffs over the nine files, reverse-applied newest first, give `a2eed0dfb`'s copies (`equal to base = True`).
- W at the end: `--porcelain --ignored` 0 lines; 0 `.pyc`; 0 `__pycache__`. Containers named 5007: 0.

## Not done, and why

- **The restructure that opens the outer transaction only when the caller is idle.** The brief makes it a separate unit; only the docstring note is in this round.
- **Advisories not in this round's list, left open:**
  - Door 5028's A3 and door 5029's A4: `HOMES` trusts a home statement whole, and matches `spine.dek_registry` for any statement that names it.
  - Door 5028's A4: `shield_judged` travels through X-1's channel.
  - Door 5028's A6: the queue answers with no session — the "any console reader" wording.
  - Door 5029's A6: the correction's own heading.
  - Door 5029's A7: the plain `assert` in `_no_owner_card`.
  - 5028 A5, carried from round 1: live elevation stops machine drafting for the card.
- **Forks F-1 and F-2** stay the founder's (batch items 30 and 31).
- **Modules not run by me this round:** the journeys, `test_api`, `test_triage_exits`, `test_workorder`, `test_verification`, `test_worker*`, `test_tenant_coherence`, and CI's Python 3.12. I ran Python 3.14 only.

## Slips, disclosed

- No `cd` in any chain.
- The repository has no new variable named `path`. My scratch sabotage runner, outside the repository, still uses one, as disclosed in round 2.
- One side effect of item 3: the drive's sign-in now runs inside the statement-logging leg, so the documented fictional sandbox password (0092) appears as a bound parameter in that class's throwaway server log. It is not person-data, and the container is destroyed at teardown.

## Revert

The whole unit, newest first:

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac16-shield-5007 revert 1c3d0ca53 70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18 c1e878570 b9975e136 5bbe48131 5ed8449a0 189e32104 6e57c90d9 8a2d91623 2fc331091 f5475ddb4 80ee4896e 883d18324 7415d1631 1587f2f1f d47384022 55029bdff 1d9f9611c 4e0304942 47e66debe 37fe59825`

## Branch tip (local, not pushed)

1c3d0ca5349f66084d7912b9e52446d8f1149262
