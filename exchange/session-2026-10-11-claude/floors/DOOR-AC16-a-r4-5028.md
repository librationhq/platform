*Saved verbatim by the orchestrating hand from door 5028's round-4 SubagentHandback message (DOOR-AC16-a round 4: the ordinary door over AC-16's round 4); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5028 · AC-16 round 4 (`1c3d0ca53..f3fa94030`, maker 5007), ordinary door · report

Verdict: **SAFE**. Nothing blocks. The build honours ruling 266 and F-2, all 17 modules are green, and I sign journey 4 for ruling 123. The hand's reading of ruling 266 rests on a condition the build does not yet meet: the console sentence does not tell the operator what to do next or who can place (A1).

## State, measured

**Opening, 07:26:45 IST:**
- W: HEAD `f3fa94030b3b7b9f1a7a0c38c3d2836f9686630f` on `claude/ac16-shield-5007`. Porcelain 0, `--ignored` 0. `.pyc` 0, `__pycache__` 0.
- Containers named 5028: 0. Others listed and untouched: 5104, 5107, 5061, 5098, 4976, 5097, 5041, 1019, 732.

**The delta:**
- `git log 1c3d0ca53..f3fa94030`: four commits, no merges.
- The numstat equals the hand's list file for file.
- All 14 files' sha256/16 at the tip match the maker's table.
- The export of `f3fa94030` was made with the walled pathspecs excluded; grepping its listing for walled paths gave `0`.

**Closing, 08:02:18 IST:**
- W: same HEAD. Porcelain 0, `--ignored` 0.
- **Bytecode:** the journey workers wrote 69 `.pyc` files and 13 `__pycache__` directories, all born at 07:40. 0 existed before my marker (07:36:16). I deleted exactly those; W has 0 of each. No other file in W is newer than the marker.
- **Containers named 5028:** 0. `test_route`'s teardown leaves its container up; the next module's start replaced it, and nothing of mine remains.
- **Scratch:** `scratchpad/5028/r4` is deleted, export included.
- **H:** I wrote nothing there. Its tree moved during my run, but only with the hand's own files.

## 1. Ruling 266 as built, against its words

**Reading.**
- `ratify` takes `person_implicating` (true/false/None). It refuses anything else and seals the value in the payload (`ratify.py:172-181`, `:208`).
- `human_lane_implicating` (`apply.py:486-509`) hands on, in order:
  - the newest `claim.ratified`/`claim.reratified` boolean;
  - else `card_implicating`;
  - else `None`.
- `None` fails safe through `_raises`.
- `fails_safe` (`:512-522`) is true when the card has a report and nobody has answered.
- The console ratify act carries the field, and its response adds `shield: UNJUDGED_RATIFY` in that case (`console_api.py:1075-1087`, `:1217-1225`).

**The sequences, driven** on a throwaway worker-5028 database. I used the real intake and walk, the console's `/ratify` and `/route` signed in as fictional seats, and `fold_staging` + `_route_ratified` as the beat. "State" is the card's (base, shield, staged count, notices).

| sequence | what happened | resulting state | what the operator is told |
|---|---|---|---|
| **S1a**: no-claim ratify, then a claim (`False`) **before** the next beat | Both `200`. Re-ratifying a `triaged` card is lawful (statespec `triage_review \| triaged → triaged`, `claim.reratified`), and the newest answer governs | `active/owner_assigned`, `default`, routed 1 | The `shield` sentence on the first response; nothing on the second |
| **S1b**: no-claim ratify, beat, then the claim | The beat routes it (1 routed, 0 drafted) | `routing_exception`, `elevated`, 0 notices | Re-ratify → `409 "a card in 'routing_exception' cannot be ratified; §5.9 allows it from ('triage_review', 'triaged')…"`; state unchanged |
| **S2**: claim (`False`) first, then beat | Routed | `active`, `default` | No sentence |
| **S3**: no-claim ratify, beat, then placements | `dean-rivera` places → `409 "dean-rivera may not place this shielded card: only the campus shield officer or its named backup may. (DRAFT, not locked)"`; `after refused placement equals before: True`. Then `shield-officer` places → `200` | `active/owner_assigned`, `elevated` | The 409 sentence |
| **S3b**: no-claim ratify on a card that resolves **no owner** (cedar HVAC) | The beat routes it to a plain `routing_exception`, **at `default`**. `dean-rivera` places → 409, raise unwound, state equal to before. `shield-backup` places → `200` | `active`, `elevated` | The ratify response had said "the card will be shielded" (A4) |
| **S4a**: U1/U4 sealed **true**, card parked (U3 ambiguous), human ratifies **false** | Routed | `active`, `default`; seal `shield_judged: not_implicating` | No sentence. The human's "no" outvotes the machine's sealed "yes" (A2) |
| **S4b**: U1/U4 sealed **false**, human ratifies **true** | Refused into exception | `routing_exception`, `elevated` | No sentence |

**Judgment.** The build honours the ruling's words and its reason:
- The operator's claim carries the determination: `IGNORE` sabotage below turns red.
- With no human or U-step answer, the routed card is elevated, refused its chain and drafts no notice.
- Journey 4's expectation changes to say so.
- The machine never presumes "no": `PRESUME` sabotage below turns red.

This matches batch item 30's framing of "fail safe" ("it is refused its chain and the machine drafts no notice"), which the selected option combines with TRV-2's field.

**Is the shield seat's placement a lawful end of "until a human ratifies"?** For Phase 1, yes:
- The human's claim works whenever a human gives it before the card routes, which is S1a.
- Once the fail-safe has fired, un-elevating would be a lowering, which TRV-1 / D-045 forbid ("no step may lower").
- It would also widen what the implicated chain sees, and ruling 259 class 2 keeps widening for the founder.
- So a re-ratification that lowers is the founder's later unit. The placement by §7.1's designated seat is the lawful human act that ends the wait.

**I confirm the hand's reading on behaviour. Its condition — "if the operator is told so on the console" — is not met:**
- `UNJUDGED_RATIFY` states the consequence only. It does not tell the operator to answer now, before the next beat, by re-ratifying. It does not say that once the card routes, only the shield officer or its named backup can place it.
- It says "will be shielded" of a no-owner card that stays `default` until placement (S3b).
- No web surface renders it: the console's ratify act is API-only (`web/src/console/Storm.tsx:24`, "READ-ONLY, deliberately"). See A1.

## 2. F-2

**Reading.** `override` raises inside its transaction. If the card is elevated afterwards — including by this placement's own fail-safe — it calls `_refuse_unless_a_shield_seat`, which requires an **active** operator holding `shield_seat` (`apply.py:756-772`, `:840-841`). The ValueError unwinds the raise; the console maps it to 409 with the sentence.

**Driven:**
- The officer places (S3) and the backup places (S3b): both `200`.
- `dean-rivera` is refused by name at the route with `409` (S3, S3b).
- With `shield-officer` deactivated, a direct `override` is refused: `shield-officer may not place this shielded card: …`, and the state is unchanged. The backup then places while the officer is out.
- **A refused placement leaves the card exactly as before**, both on an already-elevated card (S3) and on a default card raised by the placement itself (S3b): `after refused placement equals before: True` both times (card axes, shield, staged count, notices).
- `test_reporter_shield` F12 drives `dispatch.rivera`'s refusal through `override` and passes.

**Callers.** The production callers of `override` and `ratify` are `console_api.py:1265` and `:1213` only, by grep over `packages/`, `evals/` and `tools/`. Every other placement is untouched.

**The refusal's wording.** It names the actor and the roles ("the campus shield officer or its named backup"), not the current holder's handle.

## 3. Journey 4 and the re-binding (ruling 123, condition 1)

**Read whole** (+27 −2):
- The table row for leg ③ is rewritten.
- The old comment is struck and the ruling's words are quoted.
- The fridges card is ratified without the claim: `200`, `"shield"` in the response, then a beat gives `(1, 0)`, card at `routing_exception`.
- The lifts card is then ratified with `"person_implicating": False`, and the two older assertions stand unchanged: `(1, 1)` and `("active", "owner_assigned")`.

**Red with the old bytes** (journey 4 at `1c3d0ca53`'s copy, sha256/16 `0856af7b33f12674`, against the round-4 product): `AssertionError: Tuples differ: (1, 0) != (1, 1)` · `Ran 1 test in 24.391s` · `FAILED (failures=1)`.

**Green at the tip:** `Ran 1 test in 35.628s` · `OK`.

**`tools/stranger.py::check_source`:**
- with the old contract over the tip's files → `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_4_maintainer_recovers.py`;
- with the tip's contract → `ACCEPTED`.
- The contract diff is that one digest line; `reviewed_base`, `required_ids` and every other digest are untouched.

**Signing sentence:** *I, door 5028, the ordinary door, have read whole and run the bytes of `packages/spine/tests/test_journey_4_maintainer_recovers.py` at sha256 `20cffd4a069d4fea13b7774f1e8500478a38eeaa3acb1ab01478a744601a9f0d` (commit `bbfa865e0`, unchanged at `f3fa94030`). They change only leg ③'s human lane, its table row and a struck comment, exactly as ruling 266 requires. They are green against the round-4 product, and the bytes they replace are red against it. I sign them under ruling 123's condition 1. The second door's NO, the register entry, the revert and the founder's digest remain owed.*

## 4. The fixtures, the register, REG-1's seats

**Fixtures.** Both are setup only; no assertion changed.
- `test_workorder`'s `setUpClass` nulls the campus `officer` seat and inserts a fictional `dispatch.rivera` operator as `officer`.
- `test_verification`'s `Attestation` moves `officer` to `HANDLE = "dean-rivera"` (`:108`).

**Reds reproduced** by restoring each file's `1c3d0ca53` copy against the round-4 product, in the export:
- `test_workorder`: `test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one` and `test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed`, each `ValueError: dispatch.rivera may not place this shielded card: only the campus shield officer or its named backup may. (DRAFT, not locked)` · `Ran 76 tests in 23.762s` · `FAILED (errors=2)`.
- `test_verification`: `test_an_ELEVATED_refusal_then_OVERRIDE_attests_on_the_REFUSED_leaf`, `ValueError: dean-rivera may not place this shielded card: …` · `FAILED (errors=1)`.
- Both match entry 34 verbatim.

**Register.**
- Entries 33 and 34 and the round-4 note are `+30/−0` and append-only (the unit's total is `+58/−0`).
- Entry 34 carries the dated 0038 line ("the boundary is who") and does not edit 0038.
- Entry 33's verbatim before and after, and its red, match my runs.

**Sabotages re-driven** (export, restored, `cmp`-clean):
- **Seat check dropped** → `FAIL: test_F12_only_the_SHIELD_SEATS_may_place_an_ELEVATED_card` · `AssertionError: ValueError not raised`.
- **The ratified claim ignored (`IGNORE`)** → `FAILED (failures=3)`:
  - `test_a_human_ratified_IMPLICATED_is_CONSUMED`: `'no_determination' != 'implicating'`;
  - `…NOT_IMPLICATED…`: `'routing_exception' != 'active'`;
  - the console test: `'shield' unexpectedly found…`.
- **The human lane presumes "no" on `None` (`PRESUME`, mine)** → `FAILED (failures=3)`:
  - the no-claim journey: `'active' != 'routing_exception'`;
  - the console test: `None != 'No one has said…'`;
  - F11: `'not_implicating' != 'no_determination'`.

**REG-1's seat collision** (read-only, `e3fc04f14:db/migrations/0129_the_campus_seats_its_roles.sql`).
- **The operator seeds are identical**, by a regex over both files. Handles `shield-officer`/`shield-backup`, displays `Shield Officer (fictional seat)`/`Shield Officer Backup (fictional seat)`, and the password expression `crypt('meridian-sandbox', gen_salt('bf'))` all match (`identical: True`).
- **The role is represented differently.** AC-16 uses the column `operators.shield_seat` (`officer`/`backup`). REG-1 uses a `spine.operator_roles` table with `shield_officer`/`shield_backup`, `zone NULL` and `granted_by 'hand:ruling-140'`. REG-1 adds provenance and loses nothing.
- **So dropping AC-16's seed is lossless only together with re-pointing its readers to REG-1's table** (`roles.holders`): `shield_holder()`, `_refuse_unless_a_shield_seat`, S1–S4, and the two fixtures. Dropping the seed alone would leave `shield_holder()` returning `None` and F-2 refusing every placement of an elevated card. REG-1's header says the same: AC-16's re-cut "drops its own seed and its `shield_seat` column".

## 5. Modules, once each on W

Each was run with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5028 PYTHONPATH=W python3 -P -m unittest …`, one per shell call. All 17 passed:

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 38 tests in 235.315s` · `OK` |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 35.628s` · `OK` |
| `test_route` | `Ran 29 tests in 59.715s` · `OK` |
| `test_workorder` | `Ran 76 tests in 26.368s` · `OK` |
| `test_verification` | `Ran 47 tests in 234.288s` · `OK` |
| `test_triage_exits` | `Ran 36 tests in 32.266s` · `OK` |
| `test_living_loop` | `Ran 20 tests in 86.150s` · `OK` |
| `test_console` | `Ran 54 tests in 39.163s` · `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 50.519s` · `OK` |
| `test_journey_2_operator_accepts` | `Ran 1 test in 37.036s` · `OK` |
| `test_journey_3_recipient_guided` | `Ran 1 test in 41.737s` · `OK` |
| `test_journey_5_verifier_establishes` | `Ran 1 test in 33.709s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 44.007s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 13.271s` · `OK` |
| `test_stranger` | `Ran 34 tests in 5.731s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 26.079s` · `OK` |

The two "indexed copy" runs (`test_fictional_register`, `test_stranger`) ran in W itself, whose index equals HEAD.

`test_reporter_shield` printed:
- traces: 19 PASS, 8 N/A, 5 FINDING;
- `retro-elevation 100/100 · non-elevation 100/100` at seed 160016;
- `7 captured lines · 727 logged statements · … log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`;
- `ABSTAINING JOURNEY · no claim · … card routing_exception · shield elevated`.

**Other checks:**
- `tools/archmap.py --check` → `byte-equal to regeneration`, exit 0.
- **Person-data guard:** 0 lines hit, kinds `[]`, in both ranges:
  - `1c3d0ca53..f3fa94030`: **372** added lines scanned (= the numstat sum, as claimed);
  - `a2eed0dfb..f3fa94030`: 2433 lines scanned.

## BLOCKING

**None.**

## Advisory

- **A1. The hand's condition is unmet: the console does not tell the operator what to do next or who can place.**
  - `UNJUDGED_RATIFY` says only "the card will be shielded and no notice drafted". It should say, in substance: answer the reporter question by ratifying again before the card routes; once it routes, only the shield officer or its named backup can place it.
  - It is also untrue of a card that resolves no owner (S3b).
  - Nothing in `web/` renders it yet.
  - Class 3 DRAFT words do not block (ruling 259). But until the sentence changes, I confirm the hand's reading on behaviour only.
- **A2. A human "no" outvotes a sealed machine "yes"** (S4a: card active, `default`, seal `not_implicating`).
  - The maker names this reading. It is supported by §5.0's "operator-correctable" and by 266's "carries the determination".
  - It goes beyond ruling 266's question, which was cards with no answer.
  - It is the one path where a human act sends a machine-judged person-implicating report to its chain at default.
  - The routing seal does not record that the machine had said yes.
  - Recommendation: seal both answers on the routing seal, and either record the hand's reading under ruling 265 or put a one-line confirmation to the founder. Ruling 259 class 2 keeps widening for him; nothing widens against `main`, which never elevates.
- **A3. The maker's report overstates one consequence.** It says "after a no-claim ratification, the card can no longer be re-ratified with the claim". That holds only after a beat has routed the card. Before that, re-ratifying with the claim governs (S1a). The window is the beat's cadence.
- **A4. A no-claim ratified card that resolves no owner waits at `default`, with its content visible to every operator, until a shield seat places it** (S3b).
  - This is consistent with §5.0's elevation when ownership resolves (F6), and placement then raises under F-2.
  - It does not match a literal reading of "until a human ratifies, the card is elevated", nor the DRAFT sentence. Worth naming in the record.
- **A5. REG-1's re-cut condition** (section 4): AC-16's readers and fixtures must move to `operator_roles` in the same re-cut that drops the seed and the column.
- **A6. Still open, named by the maker as outside this round:**
  - `HOMES` trusts a home statement whole;
  - X-1's channel carries `shield_judged`;
  - the unauthenticated queue;
  - door 5029's A5, A6 and A7;
  - the drafting stall, which sits beside F-1.
  - Also `test_route`'s teardown leaves its container up.

## Could not verify

- CI's Python 3.12. Every run here was Python 3.14.
- Modules outside the 17 above, including `test_worker*` and `test_tenant_coherence`.
- Whether the extended whole-unit `git revert` merges cleanly under git's three-way revert. I ran no revert.
- REG-1's own tests and runtime behaviour. I read its 0129 and `roles.py` only.
- Any web rendering of the DRAFT sentences, since none exists to drive.
- Door 5029's round-4 findings.

SAFE

