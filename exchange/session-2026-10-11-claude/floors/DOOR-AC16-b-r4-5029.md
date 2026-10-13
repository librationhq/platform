*Saved verbatim by the orchestrating hand from door 5029's round-4 SubagentHandback message (DOOR-AC16-b round 4: the ruling-64(b) door over AC-16's round 4); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5029 · round 4 · the ruling-64(b) bypass vantage over AC-16 (`1c3d0ca53..f3fa94030`, maker 5007) · report

**Verdict: REFUSED, on one finding (B1).** Since round 4, one operator's "not implicated" routes a report that the machine sealed as person-implicating straight to the chain it implicates, unshielded. A later "no" also overrides the shield officer's own "yes". At round 3 the ratified lane raised that same card. The seat check, the "never lowers" claim and the ruling-123 re-binding all hold. My ruling-123 answer is NO, it does not weaken.

## State, measured first and at close
- **At the start** (`date`: Tue Oct 13 07:28:33 IST):
  - W's HEAD was `f3fa94030b3b7b9f1a7a0c38c3d2836f9686630f`, and `status --porcelain --ignored` printed 0 lines.
  - `git log 1c3d0ca53..f3fa94030` lists four commits.
  - The numstat matches the brief's (map `+2 −1`, `console_api.py` `+19 −3`, `apply.py` `+68 −14`, journey 4 `+27 −2`, `test_reporter_shield.py` `+186 −47`, `test_verification.py` `+11 −0`, `test_workorder.py` `+15 −0`, `ratify.py` `+13 −1`, contract `+1 −1`, register `+30 −0`).
  - No container named 5029.
- **The export:**
  - Made with `git archive f3fa94030 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'` under `<scratchpad>/5029/r4/`.
  - Grepping its listing for walled paths printed `0`.
  - Every sabotage was restored and `cmp`-ed against `git show f3fa94030:…` (0 each time).
  - At the end, `diff -rq` against a fresh extraction printed nothing. I first removed the 13 `__pycache__` directories that journey 4's worker subprocess wrote into my export.
- **At close** (08:01:21 IST):
  - W's HEAD is unchanged. `git status --porcelain` printed 0 tracked changes.
  - `--porcelain --ignored` now prints 13 lines: 69 `.pyc` files in 13 `__pycache__` directories, all born at 07:40:56. That is journey 4's subprocess pattern run against W. It was not my run: my journey runs ran from my export, and at 07:40:56 I had no module running (one run ended about 07:40:30; the next began 07:42:14). I left them for their owner (A9).
  - `docker ps -a … | grep -c 5029` printed `0`.
  - My scratch, export and indexed copy included, is deleted.
  - I wrote nothing in H. I did not measure H's porcelain at the start of this round; it reads 13 lines now.

## Mandate 1: the fail-safe's bypasses (driven)
`probe_r4.py` drove each case on a throwaway database under worker 5029, using the module's own fixtures and fictional seats. The run printed `Ran 8 tests in 26.556s` · `OK`.

| case | measured |
|---|---|
| **A.** The machine sealed "implicated"; one operator ratifies `person_implicating=False` | Walk route `triage_review`, `card_implicating` → `true`. Ratified by `dispatch.rivera`, who is not a seat (and not an operator row in that database). The beat gave `{'routed': 1, 'drafted': 0, …}`; the card is `active` at `seat-grounds-lighting`, shield `default`, sealed `shield_judged: not_implicating`. The claimed chain seat's queue read returned `(false, "The supervisor on the grounds desk told us to stop filing about the quad path lighting or we would lose our hours.")`. |
| **B.** `shield-officer` ratifies True, then `dean-rivera` re-ratifies False | Ratifications `[["shield-officer", true], ["dean-rivera", false]]`. Newest wins: the card is `active`, `default`, `not_implicating`. Re-ratification is open while the card is `triaged` (`statespec/model.py:246-253`). |
| **C.** No claim, then a claim, then a seat's placement, then a second beat | The first beat left the card at `routing_exception` with shield `elevated`, drafted 0. A re-ratification was refused ("a card in 'routing_exception' cannot be ratified; §5.9 allows it from ('triage_review', 'triaged')…"). The lane answer then was `null`. The shield officer's placement left the card `active` and still `elevated`. The second beat routed 0, and the shield stayed `elevated`. **Once raised, the shield is never lowered**: the only write of `shield_level` in product code is `apply.py:556` (`default` → `elevated`). |
| **D.** The placement route carrying a claim | Signed in as `shield-officer`: 200. `/route` with `person_implicating` gave **422** (`ManualRouteIn` has `extra="forbid"`, `console_api.py:1091`); without it, 200. A placement cannot slip in a determination. |
| **E.** Can the refusal's undo lower an earlier raise? | The walk had elevated the card. A non-seat `override` with `implicating=None` was `REFUSED`, and the shield stayed `elevated → elevated`. The rollback undoes only its own transaction's raise. |
| **F.** A card with no report | `fails_safe` → `false`. `route_card(implicating=None)` returned `Assignment`, the card went `active`, sealed `no_determination`. Nothing exists to raise. |
| **A beat with no mind** | Journey 4's fridges leg, below, and the AC-16 module's no-claim journey: routed 1, drafted 0, `routing_exception`, `elevated`. |

**Who may ratify.** Any named actor in the library (`_named` only), and any signed-in operator at the console (`require_operator`). No seat restriction applies (B1).

## Mandate 2: the seat check's bypasses
- **G. Inactive officer:** `REFUSED`. The active backup: `PLACED`.
- **H. Another campus:** a second synthetic tenant's seated `other-officer` was `REFUSED` on a T1 card. A `dean-rivera` seated on the other tenant was also `REFUSED` on a T1 card. The query filters `tenant_id` and `handle` against the card's tenant (`apply.py:766-769`).
- **What `shield_holder()` and the seat check read today:** only `spine.operators … active AND shield_seat IS NOT NULL` (`apply.py:581`, `:766`). REG-1's `spine.operator_roles` does not exist; `grep -rl operator_roles db/migrations packages` matched only no migration.
- **The fixtures:**
  - `test_workorder` un-seats 0129's officer, then INSERTs a new operator row, `dispatch.rivera`, with `shield_seat='officer'`.
  - `test_verification` un-seats the officer, then seats `dean-rivera` by UPDATE.
  - Both go through 0129's trigger, which admits them because the tenant is synthetic.
  - A real campus has no such path: the trigger refuses non-synthetic seats, and ruling 140 makes real seats his act. On the fictional campus the fixtures mask nothing; the real-campus consequence is A2.
- **Console placement vs direct `override`:** the console passes the authenticated `operator.handle` (F12: `dean-rivera` → 409 naming the seat). The library `override()` trusts its `actor_ref` string (A5).
- **The human-act census:** `test_human_act_actor` passes, `Ran 10 tests in 25.141s` · `OK`.
- **Sabotage: the seat check without `AND active`.** The whole module stayed green: `Ran 38 tests in 229.280s` · `OK`. No witness checks the `active` term (A1).

## Mandate 3: rulings 64(b) and 89 multisets, and ruling 123

**AST multisets (`1c3d0ca53` → `f3fa94030`).**
- **`test_reporter_shield.py`:** `assertion nodes before: 119 after: 150 | tests before: 34 after: 38`, removed 6, added 37, no skip decorators. The six removed nodes:
  1. F8 `_actor == dean-rivera`, re-pinned to `shield-officer`.
  2. F11 `seal(unjudged, lane(...)) == 'not_judged'`, re-pinned to `'no_determination'`, with `seal(defaulted, NOT_JUDGED) == 'not_judged'` added so the `not_judged` branch stays witnessed.
  3. F11 placement `== 'not_judged'`, re-pinned to `'no_determination'`, plus a new assertion that the shield is `elevated`.
  4–6. Three assertions of the old abstaining test (`_base == 'triage_review'`, shield `default`, sealed `not_judged`), replaced by four tests expecting ruling 266's behaviour.
  - The round-4 note covers each of these in before/after form, except the dropped `_base == 'triage_review'` (A6).
- **Journey 4:** `81 → 86`, removed **0**, added **5** (the fridges leg). One input changed: the lifts ratification gained `"person_implicating": False`. Its `(1, 1)` and `("active", "owner_assigned")` assertions are unchanged in text. Registered as entry 33.
- **`test_workorder` (317 → 317) and `test_verification` (413 → 413):** removed 0, added 0. Only `setUpClass` seating changed. Registered as entry 34.
- **Nothing was weakened without registration.**

**Ruling 123, condition 2.**
- `check_source` over the tip's bytes:
  - with the `1c3d0ca53` contract: `REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_4_maintainer_recovers.py`;
  - with the tip's contract: `ACCEPTED | required_ids 6 | files 14`.
- The contract keys that differ: `['files']`. The file digests that differ: only journey 4.
- The tip's journey-4 sha256 is `20cffd4a069d4fea13b7774f1e8500478a38eeaa3acb1ab01478a744601a9f0d`. That blob (`b060041683c2…`) is the same at `bbfa865e0` and at the tip, and only `bbfa865e0` touches it.
- I read journey 4's delta whole.
- **Is the instrument weakened?** I drove two regressions against journey 4:
  - the ratified lane never routing (`cards[:0]`): `AssertionError: Tuples differ: (0, 0) != (1, 0)` · `FAILED`;
  - the fail-safe off (`_raises` → `implicating is True`): `AssertionError: Tuples differ: (1, 1) != (1, 0)` · `FAILED`.
  - Each file was restored, with `cmp` 0.
  - So a regression that never routes cannot pass the `(1, 0)` leg, and the `(1, 1)` leg still demands that a beat with no mind routes and drafts.

## Mandate 4: the record
- **Append-only:** register `+30 −0` this round, `+58 −0` over the whole unit.
- **Reds against the commit messages:** the note's reds match them verbatim: `'active' != 'routing_exception'`, `'not_judged' != 'no_determination'`, F12's `ValueError not raised`, journey 4's `Tuples differ: (1, 0) != (1, 1)`, and the fixture `ValueError`s. The stranger refusal's dash differs between the register (`—`) and the commit message (`-`) (A6).
- **The revert line:** the report's 29-commit line equals `git log --format=%h a2eed0dfb..f3fa94030` (`report line == derived (29)`, 29 commits, 0 merges). The note's composite (its own commit, then `844085f1c bbfa865e0 0e2c04d9a`, then round 3's chain) is the same list.
- **My own scratch reverse-apply of all 29 diffs newest first:** `files 14: equal to base 12, absent as at base 2, other 0`.
- **Trailers:** all four commits carry `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, with no session-URL line and no `Landing-Basis` (A7).

## Mandate 5: runs (export, `SPINE_TEST_WORKER=5029`, one per call)

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 38 tests in 224.869s` · `OK` |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 53.197s` · `OK` |
| `test_route` | `Ran 29 tests in 108.953s` · `OK` |
| `test_workorder` | `Ran 76 tests in 36.278s` · `OK` |
| `test_verification` | `Ran 47 tests in 231.300s` · `OK` |
| `test_triage_exits` | `Ran 36 tests in 25.695s` · `OK` |
| `test_human_act_actor` | `Ran 10 tests in 25.141s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 46.717s` · `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 13.667s` · `OK` |
| `test_stranger` (indexed copy, which drives `check_source()`) | `Ran 34 tests in 6.584s` · `OK` |

**What `test_reporter_shield` printed:**
- Trace rows: 19 PASS, 5 FINDING, 8 N/A, 0 FAIL.
- Log and query scan: `7 captured lines · 727 logged statements · … log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.
- Seeded harness: `retro-elevation 100/100 · non-elevation 100/100`.

**The indexed copy:** a second extraction with `git init` and `git add -A` in scratch, never committed. It held 1757 indexed files: the tip's 1800 tracked files minus the 43 walled ones, which were never opened. It showed no unstaged change after the runs.

**Other checks:**
- `archmap --check`: `byte-equal to regeneration`, exit 0.
- **Person-data guard** (`non_fictional_pii` over every added line):
  - `1c3d0ca53..f3fa94030`: 372 scanned (numstat sum 372) · 0 lines hit · kinds `[]`.
  - `a2eed0dfb..f3fa94030`: 2433 scanned (numstat sum 2433) · 0 lines hit · kinds `[]`.

## BLOCKING
**B1. One operator's "not implicated" routes a report the machine sealed as person-implicating, unshielded, to the chain it implicates. Round 4 opens this path, and through it the F-2 seat boundary can be bypassed.** `human_lane_implicating` now returns the newest ratification's `person_implicating` whenever it is a bool, ahead of the sealed U1/U4 answer (`route/apply.py`, `SELECT payload -> 'person_implicating' … ORDER BY created_at DESC, staging_seq DESC LIMIT 1`). At `1c3d0ca53` the same function returned the sealed answer (`judged = card_implicating(...)`), so a sealed "implicated" always raised on the human lanes. F10, "the RATIFIED lane raises on a SEALED answer", witnessed that. Measured (probe A): a card the machine sealed `true` and parked in `triage_review`, ratified `False` by a non-seat, routes `active` to `seat-grounds-lighting` at shield `default`, and the chain seat's read returns the report's own words. Measured (probe B): the shield officer's own ratified `true` is overruled by `dean-rivera`'s later `false`. F-2 (`844085f1c`) makes an active shield seat the only hand that may place an elevated card. But any operator may ratify, so any operator can stop the card from ever being elevated. That is the bypass. F10 stays green only because it ratifies with no claim, so its name no longer measures its claim. Ruling 266 answered "a ratified or manually placed card with **no understanding answer on record**". Extending the human claim over a sealed machine "yes" is the maker's disclosed reading ("The human's ratified claim overrides the machine's answer in both directions"), which the maker asked the coordinator to check. ARCHITECTURE §5.0 calls the determination "operator-correctable" but names no seat; TRV-1 (the U4 row) says "may raise, never lower". Rulings 259 (class 2: "widening waits for his word") and 265 (the delegation excludes "widening of what a person is shown") keep a widening of what the implicated chain sees for the founder. **Cure options, the hand's to choose or the founder's to rule:**
1. A ratified `False` never lowers a sealed machine `true` or an earlier human `true`. The human may raise, or answer an abstention; this is TRV-1 carried onto the human lane. This is my first recommendation.
2. A `False` that contradicts a sealed or earlier `true` is accepted only from an active shield seat, mirroring F-2. This is my second.
3. The founder rules that any operator may correct in both directions.

Whichever is chosen needs probe A's and probe B's shapes as witnesses. None of the three moves journey 4 or the stranger contract, because journey 4's cards carry no U-step answer.

## Advisory
- **A1. No witness checks the seat check's `active` term.** Dropping it (`… AND handle = %s AND shield_seat IS NOT NULL`) leaves the whole module green (`Ran 38 tests in 229.280s` · `OK`). The behaviour is correct as driven: probe G refused the inactive officer. One assertion closes the gap: seat the officer inactive, then assert that `override` as `shield-officer` is refused.
- **A2. On a real (non-synthetic) campus no shield seat can exist** (0129's trigger; ruling 140 makes it his act). F-2 therefore makes every elevated card there unplaceable until he seats the officer and backup, which is a certain deadlock against §5.0's "never deadlocks". On the fictional campus nothing is masked. Name this precondition in the activation drafts (class 9).
- **A3. The seat is a column the app role may write, and changing it seals nothing.** 0116 grants UPDATE on `spine.operators`. The two fixtures re-seat the campus with UPDATE/INSERT and leave no record. REG-1 should seat by a sealed act.
- **A4. `human_lane_implicating` skips the worker's liveness test.** It reads the newest ratification from `spine.event_staging` without the test `_LIVE_RATIFICATION` applies, which excludes a ratification that a re-entry disowned. By reading only, not driven: a disowned ratification's claim could still be the one handed on.
- **A5. `override()` trusts its `actor_ref` string for the seat check.** The console is the authenticated boundary. F8's census checks each production caller's `implicating` value, never its actor.
- **A6. Two record details:**
  - The round-4 note summarises the abstaining journey's split but does not quote the dropped `self.assertEqual(self._base(card), 'triage_review')`. The module is unlanded, so no entry is owed.
  - The stranger refusal is quoted as "REFUSED — Refused source differs …" in the register and with "-" in the commit message. The exception's own text is "source differs from reviewed contract: …" (class `Refused`). Same substance.
- **A7. Trailers.** All four carry the old `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5`, with no session-URL line and no `Landing-Basis`. The landing commit's trailers are the hand's.
- **A8. Carried forward:**
  - round 2's A4 (`HOMES` trusts a home statement whole);
  - round 2's A6 (the correction, and now the notes, sit as paragraphs, not headed entries);
  - round 2's A7 (the plain `assert`);
  - `test_route` leaves its container behind. The maker confirms this, which establishes the cause of my round-3 A4.
- **A9. W carries 69 `.pyc` files in 13 `__pycache__` directories, born 07:40:56**, not mine (see State). Whoever ran journey 4 in W should remove them before the landing's gate.
- **A10. My departures, disclosed:**
  - The probe ran under `python3 -P -B`, not `-I`, because `fastapi` lives in the user site.
  - I edited my own scratch sabotage script once with a bare `python3 -` heredoc.
  - The indexed copy is a scratch `git init`/`git add`, never committed and since deleted.
  - There was no `cd` in any chain, and no variable named `path`.

## Could not verify
- **CI's Python 3.12.** Every run here was Python 3.14.
- **Modules outside the list:** the journeys other than 4, `test_console`, `test_living_loop`, `test_worker*` and the full oracle.
- **Git's three-way `git revert`** of the 29 commits. Only my scratch `git apply -R` was run.
- **The 43 walled files.** They are absent from the indexed copy, so `test_fictional_register` scanned 1757 of the 1800 tracked files.
- **Who wrote W's bytecode.** My timing excludes my own runs; the writer is not established.
- **A4.** By reading only.
- **The sealed 8×2×2.** It is walled.

RULING 123 (condition 2): **NO.** The re-binding binds exactly the tip's journey-4 bytes, which I read whole and which are unchanged since `bbfa865e0` (sha256 `20cffd4a…9f0d`). It moves one digest and nothing else in the contract. It does not weaken the instrument: journey 4 removes no assertion (81 → 86), and its new leg refuses both a never-routing regression and a fail-safe-off regression.

REFUSED
