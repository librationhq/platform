*Saved verbatim by the orchestrating hand from worker 5007's round-2 SubagentHandback message (M-AC16 round 2 on doors 5028 and 5029; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:56 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5007 · AC-16 round 2 · report

**All nine round-2 items are built, in ten local commits on `claude/ac16-shield-5007`.** Measured, not pushed, nothing fetched. Clock read from `date`: started 20:11 IST, finished 20:55 IST.

## State at the start

Measured at 20:11 IST:
- HEAD was `883d1832436c964197e44abfa9dea930da367cbd`.
- `git status --porcelain` and `--porcelain --ignored`: 0 lines each.
- `*.pyc` files in W: 0. `__pycache__` directories: 0.
- Containers named 5007: 0.

W was clean after door 5028's removal of its 69 `.pyc` files. Correction to the coordinator's note: journey 4 had not been run by me before this round; that `.pyc` residue was door 5028's own run (its report says so).

## The ten commits

| sha | item | what changed |
|---|---|---|
| `80ee4896e` | (1) | **The queue cells now read through the production path.** `read_queue` (`console/queue.py:285`) and `GET /api/console/queue` (`api/app.py:567`), with no hand-set seat. A new test holds the route equal to the function. Through that path the implicated seat sees the elevated card's row with its content withheld: existence shown. That cell is now a pinned FINDING pending Q-13, not a PASS. A second test pins door 5028 A2's existence leg: the export carries the elevated card's `implicated_scope`, `shield_raised` and `shield_holder`. The claimed-seat helper is renamed `_queue_claiming`, and every use says it witnesses 0038's predicate under a claim. Red first: the production read gave "row shown, content withheld" against "row withheld", and the non-disclosure count read `7 != 8`. |
| `f5475ddb4` | (2) | **The static proof derives its port list.** Every `typing.Protocol` port is found by syntax tree (WorkOrderPort, SmsAdapter, EmailAdapter today). The walk recurses through `Optional`, unions, `Annotated` and containers to any dataclass or pydantic type, so `RedactedPacketView` is reached through `CreateRequest`. The manual-entry form is read from `manual_entry_packet`'s real output on a `push_failed` order. The stored rows and `DeliveryRung` are still listed by hand; the docstring says why, and names the name-list ceiling (SB4) and the export's exclusion (X-1). |
| `2fc331091` | (3) | **The log half captures descriptors.** Fds 1 and 2 are redirected with `os.dup2` beside the DEBUG logging capture, with a canary written to fd 2. **The query half is new.** The class's throwaway database logs every statement with its bound parameters (`ALTER SYSTEM SET log_statement='all'`, reloaded and polled; `db_util` untouched). The log is parsed into statement records. An identifier may appear only in a write to its home: the report row, the envelope registry, the prose home, or the reporter's own filing (staged and folded). A marked control statement must be found. |
| `8a2d91623` | (4) | **F5 now also covers `override`:** a placement the statespec refuses takes its raise back. **F8's census checks the value and follows aliases:** the keyword must be a call to `card_implicating` or `human_lane_implicating`, never a constant; `import … as rc` is followed; a rebinding is named as a ceiling. **A new driven witness** signs in as `dean-rivera`, places a sealed person-implicating card through the console's `/route`, and sees it rise under that seat's name. No variable is named `path`. |
| `6e57c90d9` | (5) | **Every routing seal now carries `shield_judged`** (`implicating`, `no_determination`, `not_implicating` or `not_judged`), as does override's placement. No state, refusal or raise changes. Witness F11, red first (`None != 'not_judged'`). |
| `189e32104` | (6) | **The module now says which list it is.** Its docstring names the founder lane's eight surfaces, says the sealed 8×2×2 is SEALED — PENDING and not built (ruling 200), and says the registry-generated matrix is G-16's `test_access_matrix`, which this unit neither built nor changed. The banner and the table test are renamed to match. **Two cells became real checks:** the export × not-implicating cell (was a constant) now checks that the pure card's own `report.received` is in its export; the merge-history N/A gains a state half (after the drive and a beat, 0 merged cards and 0 staged `card.merged`), and its ceiling is named. |
| `5ed8449a0` | (7) | **0129 header only.** The enclosure fires only on a write of `shield_seat`. It does not fire on a `tenant_id` move or a later flip of `synthetic`, and the app role may update both columns (0116:50). This is the house pattern (0127:455, :496), and the header names it. The collision note is widened beside the old one: twelve distinct `0129_*` files in local refs (by `git log --all --diff-filter=A`), plus the ALWAYS anchor, the map's totals and the register number. Comment-stripped: still 1 ALWAYS statement and 0 RLS. |
| `5bbe48131` | (9) | **A journey where U1 and U4 abstain and U2/U3 answer** (`AbstainingJourneyTest`): real intake, walk, a named human's ratify, then the ratified organ. Measured: see the journey section below. |
| `b9975e136` | (9b) | The docstring sentence "nothing here pins [F-1] either way" is struck and corrected. Journey 4 and the new journey both pin main's behaviour on that case. |
| `c1e878570` | (8) | **Register entry 32 gets an appended correction (+2/−0),** pointing back. It replaces the two-commit revert with the whole unit, newest first, naming all 18 shas. Measured without writing the repository: the 18 diffs over the unit's 9 files, reverse-applied newest first in scratch, give `a2eed0dfb`'s copies byte for byte (`equal to base = True`). |

## The abstaining journey (item 9)

- The walk parks the card in `triage_review` and seals no route. A non-structural abstention goes to a human (`pipeline.py:718-729`).
- The ratified lane passes `NOT_JUDGED` (fork F-1). The organ result was `{'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []}`. The card is `active` at `seat-doors-access` and stays `default`, sealed `shield_judged: "not_judged"`.
- **So the fail-safe on `None` fires nowhere on this journey path.** It is reachable only by a direct call (witness F3).
- Journey 4's expectations are untouched: it ran `OK`.

## Files, `a2eed0dfb..c1e878570`

19 commits. Each row gives lines added/removed, then the sha256 first 16 hex.

| file | lines | sha256/16 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | +9 / −4 | `e76266bff0b746be` |
| `db/migrations/0129_the_shield_officer_and_the_named_backup.sql` | +115 / −0 | `fc3819b01ff04077` |
| `exchange/CHECKER_CHANGES.md` | +20 / −0 | `0eb4ac20d1127e29` |
| `packages/spine/api/console_api.py` | +4 / −2 | `e0ea1bd87098b6a2` |
| `packages/spine/route/apply.py` | +156 / −5 | `7fb87f4f69894489` |
| `packages/spine/tests/test_migrations.py` | +15 / −1 | `e210c219e0e21e00` |
| `packages/spine/tests/test_reporter_shield.py` | +1732 / −0 | `6c397b4c5dd4bf2e` |
| `packages/spine/walk.py` | +6 / −2 | `400ca1bae738a5b3` |
| `packages/spine/worker.py` | +5 / −2 | `f0331a4658c5891d` |

Round 2 alone (`883d18324..c1e878570`): 0129 +20, register +2, `apply.py` +15, `test_reporter_shield.py` +617 / −151. No other file moved. No existing checker changed this round.

## Sabotages run this round (each restored, "restored: clean")

| sabotage (door's id) | result |
|---|---|
| `read_queue` raises (SB7) | `ShieldTracesTest` ERROR in setUpClass |
| nested `_Origin \| None` carrying `reporter_ref` (SB5) | FAIL `['reporter_ref'] != []` (wire ports) |
| `manual_entry_packet` gains a `reporter_ref` key (SB9) | FAIL `['reporter_ref'] != []` |
| a `propagate=False` logger writing to the real stderr (SB6) | FAIL `['intake from ac16-trace-e@example.edu', 'intake from ac16-trace-p@example.edu'] != []` |
| intake runs `SELECT %s::text` with the reporter ref (SB10) | FAIL `['execute <unnamed>: SELECT $1::text', …] != []` (query half) |
| override's raise moved outside its transaction (SB2) | FAIL F5-placement `'elevated' != 'default'` |
| console passes `implicating=False` (SB3) | FAIL F8 census `['console_api.py:1249']` and the console drive `'default' != 'elevated'` |
| walk imports `route_card as rc` and drops the keyword | FAIL F8 `['walk.py:133']` |
| the human lane fails safe (`return judged`) | journey FAIL `'routing_exception' != 'active'` |

SB4 (a field under a name outside the list) still passes. That is named as the proof's ceiling.

## Module runs at `c1e878570` (worker 5007, one per shell call)

| module | result | time |
|---|---|---|
| `test_reporter_shield` (contains the new journey) | `Ran 34 tests in 193.977s` · `OK` | real 194.48 |
| `test_route` | `Ran 29 tests in 58.267s` · `OK` | real 58.51 |
| `test_api` | `Ran 23 tests in 74.734s` · `OK` | real 75.35 |
| `test_console` | `Ran 54 tests in 41.965s` · `OK` | real 42.39 |
| `test_access_matrix` | `Ran 6 tests in 47.912s` · `OK` | real 48.19 |
| `test_tenancy_guard` | `Ran 11 tests in 44.863s` · `OK` | real 45.15 |
| `test_schema_immutability` | `Ran 5 tests in 37.728s` · `OK` | real 37.96 |
| `test_migrations` | `Ran 10 tests in 0.486s` · `OK` | real 0.58 |
| `test_suite_integrity` | `Ran 6 tests in 48.947s` · `OK` | real 49.24 |
| `test_fictional_register` | `Ran 13 tests in 17.624s` · `OK` | real 17.80 |
| `test_triage_exits` | `Ran 36 tests in 48.951s` · `OK` | real 50.03 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 55.320s` · `OK` | real 56.53 |

What the shield module printed:
- **Traces:** 19 PASS, 8 N/A, 5 FINDING, 0 FAIL. The five findings are queue × implicating × chain reader; card × implicating × both readers; export × implicating × both readers.
- **Seeded harness:** seed 160016, four chains, retro-elevation 100/100, non-elevation 100/100. The 200 walks took 45.4 s.
- **Log and query scan:** 5 captured lines; 721 logged statements; identifiers at home in 60; log hits 0; leaks 0 beside the one control statement.

**Other checks:**
- `python3 tools/archmap.py --check`: "byte-equal to regeneration", exit 0.
- **Person-data:** `non_fictional_pii` over every added line of `git diff -U0 a2eed0dfb..HEAD`. 2062 lines scanned (equal to the numstat sum), 0 hit, kinds `[]`.
- **Bytecode:** journey 4's worker subprocess wrote 69 `.pyc` files and 13 `__pycache__` directories into W. All were newer than my pre-run marker, and 0 existed before. I deleted exactly those, so W has 0 of each.
- `git status --porcelain --ignored`: 0 lines. Containers named 5007: 0.

## Not done, and why

- **The sealed 8×2×2.** It is SEALED — PENDING (ruling 200). The module docstring now says so.
- **The floor's "registry-generated full matrix" leg** is G-16's `test_access_matrix`. This unit neither built nor changed it.
- **S3's true scope.** It proves the officer-to-backup fallback in `shield_holder` and that a placement by the holder is accepted. The product does not route a case to the holder and does not refuse anyone else; that is fork F-2.
- **The static proof is a name-list proof.** A reporter value under a name outside `IDENTIFYING` passes it (SB4); this is named in the code.
- **The query half's homes are the four write sites listed in `HOMES`.** A leak through one of those statements (for example a second copy of the reporter ref inside the same filing's payload) is not separated out. The scan covers one walk-and-beat drive, with no uvicorn or API process logs.
- **Not addressed, because they were not in this round's list:**
  - Door 5029 A8: `route_card`'s outer transaction changes the lock guarantee for a caller that is already inside a transaction. Every production connection is autocommit, by reading.
  - Door 5028 A5: elevation stops machine drafting for the card. That belongs beside F-1.
- **Not run by me:** journeys 1, 2, 3 and 5, `test_worker*`, `test_workorder`, `test_verification`, `test_tenant_coherence`, `test_human_act_actor`, and CI's Python 3.12. I ran Python 3.14 only.
  - The new `shield_judged` key rides every routing seal. A grep found no test that pins exact route-seal key sets; the two exact key-set pins found are on other seals, a discharge (`test_console_holds.py:419`) and a page (`test_governed_handoff.py:3196`). That is a reading, not established by running them.

## Forks, still the founder's (batch items 30 and 31)

- **F-1:** an outage-parked card with no U-step answer, on a human lane. The build now records that it was not judged (`shield_judged: "not_judged"`). The interim behaviour is pinned by journey 4 and by the abstaining journey; a ruling to fail safe moves both.
- **F-2:** whether placement of an elevated card is refused to anyone but `shield_holder`.

## Slips, disclosed

My scratch sabotage runner (`…/scratchpad/5007/sabotage.py`, outside the repository) uses `path` as a variable name. There was no `cd` in any chain this round.

## Revert

The whole unit, newest first:

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac16-shield-5007 revert c1e878570 b9975e136 5bbe48131 5ed8449a0 189e32104 6e57c90d9 8a2d91623 2fc331091 f5475ddb4 80ee4896e 883d18324 7415d1631 1587f2f1f d47384022 55029bdff 1d9f9611c 4e0304942 47e66debe 37fe59825`

The 18 commits before `c1e878570` are measured to reverse-apply cleanly in that order. `c1e878570` appends two lines at the register's tail.

## Branch tip (local, not pushed)

c1e8785701cd91bb24c792127451667e735280a6
