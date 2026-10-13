*Saved verbatim by the orchestrating hand from door 5028's round-5 SubagentHandback message (DOOR-AC16-a round 5 under §4.8b, the ordinary door over AC-16's round 5, `f3fa94030..002fd26e9`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:29 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5028 · AC-16 round 5 under §4.8b (`f3fa94030..002fd26e9`, maker 5007), ordinary door · report

Verdict: **SAFE**. Your round-4 A1, A2 and A4 are cured, and door 5029's B1 cure holds. Every red I re-drove fails as claimed, and all 11 modules are green. Two gaps remain, both advisory:
- three of the four routing seals can lose `shield_answers` without any test noticing (A1);
- an operator whose "not implicated" is outranked gets no word of it (A2).

## State, measured

**Opening, 13:06:33 IST:**
- W: HEAD `002fd26e9a363e707dfff8c8f6514b8c3ed982ee` on `claude/ac16-shield-5007`. Porcelain 0, `--ignored` 0. `.pyc` 0, `__pycache__` 0.
- Containers named 5028: 0. Others listed and untouched: 5064, 5063, 5114, 4956, 1019, 732.
- Load: 10.66.

**The delta:**
- `git log f3fa94030..002fd26e9`: five commits, no merges.
- The numstat equals the brief's file for file.
- All six round-5 files' sha256/16 match the maker's table. Journey 4 is untouched at `20cffd4a069d4fea`.
- The export of `002fd26e9` was made with the walled pathspecs excluded; grepping its listing for walled paths gave `0`.

**Closing, 13:27:58 IST:**
- W: same HEAD. Porcelain 0, `--ignored` 0, `.pyc` 0. Files newer than my marker (13:14:05): 0.
- **Bytecode:** journey 4's worker wrote 69 `.pyc` files and 13 `__pycache__` directories, born 13:18, none before the marker. I deleted exactly those.
- **Containers named 5028:** 0.
- **Scratch:** `scratchpad/5028/r5` is deleted.

**On door 5029's round-4 A9.** The 69 `.pyc` files born 07:40:56 that it saw in W were mine, from my round-4 journey-4 run. I deleted them by marker at 08:01, as my round-4 report says.

**Trailers.** `3e878e983` and `f1aac85e2` carry the bare `Claude-Session: libration-phase-1-784211`. As the brief says, the squash carries the proper trailers. Noted, not blocking.

## 1. A2: both answers on every routing seal

**Reading.**
- `shield_answers()` is public (`apply.py`). It returns `{"machine": card_implicating(...), "human": human_answers(...)}`.
- `route_card` computes it once, before its transaction, and seals it in all three branches (`:753`, `:804`, `:819`).
- `override` seals it on the placement (`:922`).

**The maker's red-first, re-driven.** With all four `"shield_answers"` lines deleted:
- `FAIL: test_F10_…even_when_a_human_says_NO` · `AssertionError: None != {'machine': True, 'human': [False]}`
- `FAIL: test_F13_…` · `AssertionError: None != {'machine': None, 'human': [True, False]}`
- `Ran 2 tests in 17.999s` · `FAILED (failures=2)`.

**My own drive, seals with no human answer** (throwaway worker-5028 database):

| path | seal |
|---|---|
| walk, machine yes | `('route.exception', {'human': [], 'machine': True}, 'implicating')` |
| walk, machine no (success branch) | `('route.resolved', {'human': [], 'machine': False}, 'not_implicating')` |
| no-claim ratified abstained card | `('route.exception', {'human': [], 'machine': None}, 'no_determination')` |

So "no human answer" is `human: []`.

**The gap.** Deleting `shield_answers` from the success branch, the no-owner exception and the placement leaves `ElevationAtRouteTest` + `AbstainingJourneyTest` green: `Ran 20 tests in 39.671s` · `OK`. Only the elevated refusal's seal is witnessed. See A1.

## 2. A1: the console sentence

**The text:** "Answer whether this report implicates a person by ratifying again before the card routes. Once it routes unanswered, only the campus shield officer or its named backup can place it. (DRAFT, not locked)"
- 14 and 16 words; "will be shielded" is gone.
- It now says what to do next and who can place.
- It is true of both cases, by my round-4 drives S1a, S3 and S3b.

**Red.** With the old sentence put back in the export: `AssertionError: 1 != 2 : ['No one has said whether this report implicates a person, so the card will be shielded and no notice drafted.']` · `FAILED (failures=1)`.

**The test's reach:**
- **Wider on length:** two sentences of at most 20 words each, against one total of at most 20.
- **Narrower on content:** the two phrases "ratifying again before the card routes" and "only the campus shield officer or its named backup" are required, and "shielded" must be absent.
- On balance it binds the substance more tightly.

**A stale message.** The equality assertion's message still reads "the operator was not told the card will be shielded…". See A4.

## 3. A4: the no-owner case

**The witness bites.** Under "the placement raises only on `True`" (`implicating is True` in `override`):
- `FAIL: test_a_NO_OWNER_card_ratified_UNANSWERED_waits_at_default_and_only_a_SHIELD_SEAT_places_it` · `AssertionError: ValueError not raised` · `Ran 5 tests in 18.712s` · `FAILED (failures=1)`.

**The reading of §5.0 is sound.**
- §5.0 fires retro-elevation "when routing resolves an own-chain owner". With no owner there is no chain to refuse.
- When the placement names one, an unanswered lane is `None`, which raises, so F-2 binds.
- Raising at route would add a trigger §5.0 does not name.
- The residue, named in the code and the note: while it waits, the card sits at `default` and its content is visible to operators.
- The sentence no longer promises otherwise.

## 4. B1's cure, read as the ordinary door

**`human_lane_implicating` returns the maximum of the answers on record:**
- any `True`, the machine's or a live ratification's, wins;
- else any `False`;
- else `None`, which fails safe.

**`human_answers()` reads only live ratifications:**
- sealed ones under `_LIVE_RATIFICATION`, with no re-entry after the row;
- staged ones with no re-entry staged after them;
- booleans only.

**The moved block, compared by syntax tree** between `f3fa94030:worker.py` and `002fd26e9:route/apply.py`:
- `_REENTRY` identical.
- `_LIVE_RATIFICATION` identical.
- `_LIVE_PARAMS` is spelled `(list(REFINEMENT['operator_ratify']), …)` where the worker had `(list(RATIFICATION_LITERALS), …)`. That is the same value: `triage/ratify.py:389` defines `RATIFICATION_LITERALS = REFINEMENT["operator_ratify"]`. The register note discloses it; the code comment's "unchanged" is loose by one name.
- The worker now assigns none of the three and imports all of them. One spelling, no drift.

**Sabotages:**
- **"The newest human answer wins" (the maker's)** → F10 and F13 each `AssertionError: 'default' != 'elevated'` · `Ran 15 tests in 19.054s` · `FAILED (failures=2)`.
- **"The machine's answer ignored on the human lane" (mine)** → `FAILED (failures=2)`:
  - F10 `'default' != 'elevated'`;
  - F11 `'no_determination' != 'not_implicating'`.
- **"Liveness dropped from `human_answers`' sealed read" (mine)** → F14 `AssertionError: False is not None : a ratification the re-entry disowned was handed on`.

**F10 is stronger.** It now ratifies `False` over a sealed `True`, which is probe A, and asserts:
- `(drafted, failures) == (0, [])`;
- `elevated` and `routing_exception`;
- `shield_judged == "implicating"`;
- both answers.

The old case (no claim over a sealed `True`) is subsumed: my machine-ignored sabotage reddens F10.

**Probe A through the console, driven.** `dean-rivera` ratifies `"person_implicating": false` on a card whose machine answer is yes, parked by an ambiguous U3.
- The response is `{'ratified': True, 'card_id': …}`, with no sentence.
- The beat then refuses it, `elevated`, with seal `{'human': [False], 'machine': True}`.
- The operator is not told that their "no" did not govern. See A2.

## 5. 5029's A5 and A1

**The docstring is true of the code.**
- The console's `/route` passes `actor_ref=operator.handle` (`console_api.py:1272`) under `Depends(require_operator)`.
- `ManualRouteIn` has `ConfigDict(extra="forbid")` with `owner_ref` and `reason` only (`:1096-1100`).

**F12's inactive-officer assertion bites.** With `active` dropped from the seat check: `FAIL: test_F12_…` · `AssertionError: ValueError not raised` · `Ran 1 test in 17.559s` · `FAILED (failures=1)`.

## 6. The round-5 note (+59/−0; the register is +117/−0 over the unit, append-only)

Checked programmatically against the sources, with whitespace normalised:
- **The three options** are each verbatim in `floors/DOOR-AC16-b-r4-5029.md` and in the register: `True × 3`.
- **5029's verdict quote** is verbatim in its report: `True`.
- **My verdict quote** is verbatim in mine: `True`.
- **My journey-4 signing sentence** in the register is identical to my report: `True`.
- **The activation sentence** is in the register (`True`), and the identical text is in H's `exchange/SHEET-DRAFTS.md` (`True`). The register's copy is confirmed.

The note also carries the reasons for option 1, every red with before and after, the extended revert and the doors owed. All match my re-drives. The landed checkers (journey 4, the contract, `test_workorder`, `test_verification`, `test_migrations`) are byte-unchanged since `f3fa94030`, and `check_source` → `ACCEPTED`.

## 7. Modules, once each on W

Each was run with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5028 PYTHONPATH=W python3 -P -m unittest …`, one per shell call. All 11 passed:

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 41 tests in 164.650s` · `OK` |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 29.458s` · `OK` |
| `test_route` | `Ran 29 tests in 59.847s` · `OK` |
| `test_workorder` | `Ran 76 tests in 22.058s` · `OK` |
| `test_triage_exits` | `Ran 36 tests in 20.651s` · `OK` |
| `test_console` | `Ran 54 tests in 20.614s` · `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 23.377s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 42.068s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 14.623s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 18.215s` · `OK` |
| `test_verification` | `Ran 47 tests in 188.880s` · `OK` |

`test_reporter_shield` printed:
- traces: 19 PASS, 8 N/A, 5 FINDING;
- `retro-elevation 100/100 · non-elevation 100/100` at seed 160016;
- `7 captured lines · 744 logged statements · … log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.

**`test_verification`'s load condition.** When I first reached it the 1-minute load read 11.16, then 10.30, so I held it. It read 9.72 immediately before I ran it, and I ran it once.

**Other checks:**
- `tools/archmap.py --check` → `byte-equal to regeneration`, exit 0.
- **Person-data guard:** 0 lines hit, kinds `[]`, in both ranges:
  - `f3fa94030..002fd26e9`: **340** added lines scanned (= the numstat sum, as claimed);
  - `a2eed0dfb..002fd26e9`: 2741 lines scanned.

## BLOCKING

**None.**

## Advisory

- **A1. `shield_answers` is witnessed on one of its four seals.** Deleting it from the success branch (`apply.py:804`), the no-owner exception (`:819`) and the placement (`:922`) leaves leg 1 and the journeys green (20 tests OK). F10 and F13 both read the elevated refusal's seal. This is the same class as round 2's `shield_judged` gap, which F11 cured. Behaviour is unaffected; the record field can silently go missing.
- **A2. An operator whose "not implicated" is outranked is not told.**
  - In probe A through the console, the ratify response is a plain 200. The card is then refused, elevated.
  - The record carries both answers, so it is auditable. But the person who acted reads nothing.
  - Recommendation: a DRAFT sentence (class 3) on the ratify response whenever a `True` already on record outranks the human's `False`.
- **A3. Option 1 means no human, the shield officer included, can correct a machine false positive.**
  - The card stays elevated, its notice is not drafted, and its work order is withheld (ruling 75) until a shield seat places it, and still withheld after.
  - That is the protective choice under ruling 259 class 2; option 2 is the founder's if he wants it.
  - Worth one line in the batch so he sees the cost beside the protection.
- **A4. Nits.**
  - The console test's message still says "the card will be shielded".
  - The moved block's comment says "unchanged" while `_LIVE_PARAMS` changed spelling (same value; the note discloses it).
- **A5. Still open, named by the maker as outside this round:**
  - REG-1's re-cut (seed, column, readers, fixtures; 5029's A3);
  - `HOMES` trusts a home statement whole;
  - X-1's channel, which now carries `shield_answers` as well;
  - the unauthenticated queue;
  - the drafting stall beside F-1;
  - `test_route`'s teardown leaves its container up.

## Could not verify

- CI's Python 3.12. Every run here was Python 3.14.
- Modules outside the 11 above. That includes journeys 2, 3 and 5, `test_living_loop` and `test_stranger` this round; the contract check itself was run (ACCEPTED).
- Whether the whole-unit `git revert` merges cleanly under git's three-way revert. I ran no revert.
- Door 5029's round-5 findings.

SAFE

