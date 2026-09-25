# Door 4479: U2h, no refusal quotes a caller's word

Checker: worker 4479, Claude Opus 5.5. I built none of this, spawned no agents and delegated nothing. This is a report only. Under ruling 89, only a BEHAVIOUR or SECURITY finding blocks; everything else is advisory.

## Tip pinned

- **Branch.** `claude/u2h-no-echo-4477` at `a2acd700e3b46fc4fa49ff1bdbe14f5cf9b7656c`.
  - It is one commit over `2964a05c699933b6aa33210cf607f6ca4b30dba2` (U2g): `git rev-list --count 2964a05c..a2acd700` = 1.
  - The worktree is `/Users/deepankerseth/Work/.libration-platform-worktrees/u2h-4477`.
- **`git diff --numstat 2964a05c a2acd700` matches the brief:**

  | File | + | − |
  |---|---|---|
  | `verification.py` | 1 | 1 |
  | `assign/store.py` | 2 | 2 |
  | `console_api.py` | 27 | 17 |
  | `test_verification.py` | 21 | 0 |
  | `test_console_dispatch.py` | 46 | 0 |
  | `test_console_text_boundary.py` | 23 | 2 |

- **The maker's worktree was only read.**
  - Every run used `PYTHONDONTWRITEBYTECODE=1`.
  - Before the first run and after the last:
    - HEAD was `a2acd700`;
    - `git status --porcelain` was empty;
    - `git status --porcelain --ignored` matched the first snapshot (20 existing `__pycache__/` entries, unchanged).
  - Sabotages, the base comparison and the landing ran in three scratch worktrees that I created and then removed.
- **Resumed session.** The session was cut once by a network error. On resuming:
  - `docker ps -a --filter name=spine-intake-test-pg-4479` was empty;
  - no worktree or scratch folder named for 4479 existed;
  - no test had run before the cut.

  Every verbatim line below comes from runs after the resume.
- **Evidence** is in `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/4479/`:
  - `probe_u2h.py`, with its outputs `probe_tip.txt`, `probe_base.txt` and `probe_combined.txt`;
  - `regex_equiv.py` and `regex_equiv.txt`;
  - `runs/` (the `tip`, `tip-extra`, `land` and `land-extra` summaries and logs, plus `sab_*.log`);
  - `sabotage.py`, `run_sabotage.sh`, `run_modules.sh`, and the snapshots `maker-*.txt`.
- **Markers.** Every probe marker is door-made, random per run, and never printed. Printed text is redacted to `<MARK>`, `<FRAG>` or `<GHOST>`.

## Verdict in one paragraph

- **All three echoes the unit targets are gone.** Driven with random markers on the tip:
  - the unknown attestation code;
  - an unknown assignee;
  - a departed seat, on the assign and reassign doors.

  Each answers a 409 with none of the marker's 6-character pieces in the body, the headers or any log line. On U2g the same probes echo 11 of 11 pieces.
- **`harmed_recipients` now meets 0050's own rule at the edge.** `[!-~]{1,64}` is `memberships_member_ref_is_a_name` (`0050:102–103`), and the live catalog shows the same rule. Python and PostgreSQL agree on all 286 edge strings.
  - Every non-conforming ref is refused before the route's connection opens: 65 characters, whitespace only, an inner space, a TAB, non-ASCII, a NUL, a zero-width space, or a list that is all blank. The answer is a value-free 422.
  - Every lawful list is staged exactly as sent: 1 to 64 printable characters, duplicates, `[]`, and 500 refs.
- **Dropping `storable_text` here is sound.** An exhaustive check over every code point shows the regex admits only U+0021–U+007E. It never admits a NUL, a surrogate or whitespace.
- **Retiring the "every ref is blank" branch is honest.** Every admitted character is visible, so no admitted input can reach it. `test_reason_visible`'s invisible-ref witness now gets its 422 from the model alone: drop the rule and it answers 404.
- **Tests.** All 12 modules are green. Five sabotages go red where they should, including both of the brief's.
- **Landing.** It lands on current `origin/main` without conflict. U2g and U11g are already on main as patch-identical cherry-picks. It is green there.
- **The third echo is real, and it is unchanged on main.** `confession.py:171` returns a whole, email-shaped, operator-typed member ref in the confession route's 409. I judge it SECURITY-class person-data. It is not a blocker for this landing: it is pre-existing, outside the unit, and this unit narrows it rather than widens it. It should be the next unit.

**No BLOCKING finding.**

## Item 1: Behaviour

**Probe.** Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4479 python3 4479/probe_u2h.py <root> <label>`. It uses `db_util` with container `spine-intake-test-pg-4479` on port 9980, and removes the container at the end.

- **Roots:**
  - tip: the maker's worktree;
  - base: a scratch worktree at `2964a05c`;
  - combined: main plus U2h.
- **Checks on every answer:**
  - status and shape;
  - every 6-character piece of the marker, searched in the body, the headers, and every log record (root and every logger at DEBUG);
  - a `mock.patch.object(console_api, "_conn", wraps=…)` spy, to see whether the route opened its connection;
  - a cursor spy on `psycopg.Cursor.execute`.

### The refusals the unit rewrote

The tip and combined lines are identical apart from their label. Verbatim from `probe_tip.txt` and `probe_base.txt`, cut to 170 characters:

```
[tip]  attest unknown printable code: 409 echo=none route_conn_opened=True queries_carrying_mark=0 | str 'that reason code is not one of the ratified attestation reason codes (affected_people_unreachable · contact_would_create_safety_or_privacy_risk · effect_requires_instrume' | names every ratified code (6): True | staged +0
[base] attest unknown printable code: 409 echo=11 … | str "'<MARK>' is not one of the ratified attestation reason codes (…"
[tip]  attest unknown code with a space and a non-ASCII letter: 409 echo=none … names every ratified code (6): True | staged +0
[tip]  attest a real code plus a marker tail: 409 echo=none … names every ratified code (6): True | staged +0
[tip]  attest CONTROL real code: 200 … {"resolve": "verified_resolved", "class": "operator_attestation", "attested_by": "door-4479-seat"}
[tip]  assign ghost ref: 409 echo=none … | str 'that assignee matches no operator seat in this campus: an assignment to a seat the directory has never witnessed is one nobody can ever acknowledge — the locked room the '
[tip]  assign departed seat's ref: 409 echo=none … | str 'that seat has left (0092: disabled, never deleted): a disabled seat cannot sign in to acknowledge, and handing it live work re-creates the locked room'
[tip]    assignment rows after the two refusals: 0
[tip]  assign CONTROL real seat: 200
[tip]  reassign ghost ref: 409 echo=none … facts(no-seat,has-left)=(True, False)
[tip]  reassign departed seat's ref: 409 echo=none … facts(no-seat,has-left)=(False, True)
[tip]    open row after the two refusals: state=assigned assignee_is_day_seat=True
[tip]  reassign CONTROL real seat: 200
[base] assign ghost ref: 409 echo=11 … "'<MARK>' matches no operator seat …"   (reassign and departed alike: echo=11)
```

- **The departed-seat fixture** is a shape-lawful marker handle, seated with `active=false`, the way 0092 does it.
- **The cursor spy.** `queries_carrying_mark=1` on the assign probes is the directory lookup `SELECT active FROM spine.operators WHERE tenant_id = %s AND handle = %s`. That lookup is by design and is not an echo.
- **The attest 409** names all six codes, read from `spine.verification_params` (`verification.py:239–246`), and stages nothing.

### `harmed_recipients` at the edge

Each probe ran on a fresh card, with the ref following a lawful named ref.

| Element(s) | Tip / combined | Base (U2g) |
|---|---|---|
| 65 characters | 422 `value_error`: the rule's words | 200, staged `[27, 65]` |
| 200 characters | 422 `value_error`: the rule's words | 200, staged `[27, 200]` |
| 201 characters, 5000 characters | 422 `string_too_long`, `Invalid input.` | same |
| `"   "` among named | 422, the rule's words | 200, **silently filtered** to `[27]` |
| inner space; display-name shape `x <member-…@example.edu>` | 422, the rule's words | 200, staged as typed |
| non-ASCII; TAB inside | 422, the rule's words | 200, staged as typed |
| NUL inside | 422, the rule's words | 422 `Text contains an unsupported null character.` |
| U+200B among named | 422, the rule's words | 200, **silently filtered** |
| `""` among named; `["", ""]` | 422 `string_too_short`, `Invalid input.` | same |
| `["  ", " "]`; `["​"]` (all blank or invisible) | 422, the rule's words (model) | 422, the route's retired "every ref is blank" sentence |
| 501 refs | 422 `too_long`, `Invalid input.` | same |
| escaped `\ud800` inside (raw JSON) | 422 `string_unicode`, `Invalid input.` | same |

- **Every tip refusal** has exactly these properties:
  - keys `['loc','msg','type']` and loc `["body"]`;
  - `echo=none` and `route_conn_opened=False`;
  - `queries_carrying_mark=0` and `staged=[]`.
- **The rule's words**, verbatim: `Value error, a harmed-recipient ref is a member ref — printable ASCII, no spaces, at most 64 characters (0050's own CHECK, refused here first, with words)`. The sentence is fixed; it carries no value.
- **Controls, tip = base = combined.** Each answers 200 and is staged exactly as sent (`staged_exactly=True`):
  - `[named, "m"*64]`;
  - `["!"]`;
  - every printable punctuation mark, with no space;
  - `[named, named]`;
  - `[]`, which gives `harm_correction=false`;
  - 500 refs.

### Is `[!-~]{1,64}` exactly 0050's rule?

- **The source.** `db/migrations/0050_the_memberships_mirror.sql:102–103` reads `CONSTRAINT memberships_member_ref_is_a_name CHECK (member_ref ~ '^[!-~]{1,64}$')`.
  - `git grep` finds no later migration that touches that constraint.
  - `0051` only adds a unique key, `superseded_at` and a trigger.
- **The live catalog** after every migration (`regex_equiv.txt`): `CHECK ((member_ref ~ '^[!-~]{1,64}$'::text))`, with UTF8 and `en_US.utf8`.
- **Equivalence.** `re.fullmatch(r"[!-~]{1,64}", s)` against PostgreSQL's `s ~ '^[!-~]{1,64}$'` gave `cases=286 mismatches=[]`. The cases were every character U+0001–U+00FF, lengths 64 and 65, a trailing and a leading newline, and Unicode traps (U+212A, U+017F, U+0130, U+FF71, U+200B, U+FEFF, U+3000).
- **The column itself agrees.** 64 characters is accepted; 65, `ab c`, `é` and `a\n` are refused by `memberships_member_ref_is_a_name`.

### Is dropping `storable_text` on these refs sound?

Yes. `storable_text` only refuses a NUL or a lone surrogate and returns the value untouched (`session.py:547–565`), so removing it loses nothing.

Exhaustive check over U+0000–U+10FFFF:
- `regex admits only 0x21-0x7e … True`;
- `regex refuses every lone surrogate: True`.

So no NUL, no surrogate and no whitespace passes. S2 below shows the rule is now this field's only NUL guard, and that the guard is witnessed: drop the rule, and B2's NUL probe becomes a 500 again.

### Was retiring the "every ref is blank" branch honest?

Yes.
- **The predicate.** `has_visible_character` is `any(c.isprintable() and not c.isspace() …)` (`reasons.py:102`).
- **The proof.** `chars 0x21-0x7e failing has_visible_character predicate: []`. So every element that passes the model is visible. Before this unit, the filter `named` equalled `body.harmed_recipients` and `body.harmed_recipients and not named` was false for every admitted input. Both removed lines were dead.
- **The witness.** `test_reason_visible.Routes.test_a_correction_refuses_an_all_INVISIBLE_harmed_name` (`:1387`) is green on the tip. With the rule dropped (S2), six of its seven values answer `404 != 422`: the act's own empty-harmed `ValueError` meets the route's flat-404 mapping. So its 422 now comes from the model and from nothing else. That coupling is witnessed.
- **The act's own filter.** `issue_correction` still filters (`notify/correction.py:76–84`), which is now the identity on route input. The route (`console_api.py:2497–2503`) is its only production caller: `grep -rn "issue_correction(" packages tools evals crucible`, excluding tests, finds only `console_api.py`.

### The changed control (`"m" * 200` → `"m" * 64`)

**Honest.**
- At U2g, a 200-character ref was lawful, and the control proved that the bound was inclusive.
- Under U2h, 200 is refused (probe above), so the control had to move.
- `"m" * 64` proves that the new upper bound is inclusive and staged exactly, and A4's 65-character probe pins the other side.

**The strike form matches the repository's practice.** The form is `~~the 200-character bound included~~ the column's 64-character bound included (U2h, door 4472 A4: …)` (`test_console_text_boundary.py:252`). It is the `~~old~~ new (attribution)` form, as on main's `assign/store.py` (`AND ~~THE SEAL'S ACTOR~~ THE SEAL CAN, ALONE`).

## Item 2: Security

- **f-strings in the changed hunks.**
  - The added source lines in the three changed modules contain no f-string, `.format(` or `%s`/`%r` formatting.
  - Three removed lines were quoting f-strings: `{ref!r}` ×2 and `{reason_code!r}`.
  - The one f-string left in a changed statement (`verification.py:246`) interpolates `codes`, which is read from `spine.verification_params`, not from the caller.
  - The only added `raise` is the fixed-sentence `ValueError` at `console_api.py:2436`.
- **Driven.** The item 1 probes found no piece of any marker in any refusal, header or log line, on the tip or on the combined bytes.
- **Fixtures.**
  - The only email in added lines is `member-zoe@example.edu`, which already exists on the base in `test_intake.py`, `test_human_act_actor.py` and `test_console_text_boundary.py`.
  - There is no phone-shaped digit run.
  - The new constants are door-made ASCII markers, described in the tests as fictional.
- **Marks.** `git diff 2964a05c a2acd700 | grep -E '^[+-]' | grep -v '^+++\|^---' | grep -c '⌁\|⚑'` → `0`.
  - The ⌁/⚑ counts per file are equal on base, tip, main and combined (store.py 4, console_api 5, test_console_dispatch 2, the rest 0).
  - The ⚑ lines of main's `test_console_dispatch.py`, restored byte-identical by `016bff84`, are byte-identical in the combined bytes.
- **SQL.**
  - One statement was added: a test fixture `INSERT INTO spine.operators (tenant_id, …) VALUES (%s, …)` that binds `tenant_id = TENANT` (`test_console_dispatch.py`, the new test).
  - No SELECT, UPDATE or DELETE was added.
  - `test_tenancy_guard`: `Ran 11 tests in 16.324s`, `OK`.

**Item 2 result: nothing in the diff echoes, leaks or crosses a tenant. Not blocking.**

## Item 3: The third echo, judged

### Driven through the console routes

For each case the probe:
1. walks a card to an approved notice (`assess_and_draft` + `record_approval`) and folds it;
2. POSTs `/corrections` with `corrects_notice_id`;
3. folds;
4. POSTs `/confessions` with a future expiry.

The ghost is a fictional email-shaped ref, `member-<14 random>@example.edu`, with no membership row. Verbatim from `probe_tip.txt`; `probe_combined.txt` is identical:

```
[tip] correction [ghost email-shaped ref]: 200 …
[tip] confession [ghost email-shaped ref]: 409 echo=9 route_conn_opened=True queries_carrying_mark=1 | str "harmed members ['<GHOST>'] have no resolvable membership in this tenant: a confession's Recipients are built from REAL membership evidence, so a person with none cannot b" | whole ref in body: ['ghost'] | resolvable member named: False | ref in any log line: False
[tip] confession [real member, ghost email-shaped ref]: 409 echo=9 … whole ref in body: ['ghost'] | resolvable member named: False
[tip] correction [real member, display-name shape w/ spaces]: 422 … (the rule's words)
[tip] confession CONTROL [real member]: 200 … "approved_by": "door-4479-seat"
[base] correction [real member, display-name shape w/ spaces]: 200 …
[base] confession [real member, display-name shape w/ spaces]: 409 echo=4 … whole ref in body: ['spaced']
```

- **The echo.** The 409 body carries the whole ref. It is raised at `confession.py:170–176` (`:171–172` on main) and passed through by `console_api.py:2616` (`detail=str(e)`).
- **What is not echoed.** A resolvable member in the same list is not named. No log record carries the ref.
- **Only the tip narrows it.** On U2g a display-name-shaped ref with spaces also reached this echo; on the tip it is refused at the edge.

### Is an operator-typed membership ref person-data?

**Yes.**
- 0050's own header says "`member_ref` is a person, `entity_ref` is a place — the PAIR is the map" (`0050:45`).
- The fixtures model a member ref as a campus email (`member-…@example.edu`), which is a direct identifier.
- The repository's own discipline says this value must not come back:
  - `PersonDataInNotice` "Names the KIND and the WHERE, never the value … because a value echoed into a traceback commits the leak the guard exists to prevent" (`notify/templates.py:176–182`);
  - the ledger holds that on "the operator console — the one place 0015 exists to keep person-data out of", "THE PAYLOAD'S KEYS TRAVEL; ITS VALUES DO NOT", and that rendering values is "a person-data ruling … flagged, not taken" (`console/ledger.py:57–62`).
- The seat that authorizes a confession need not be the seat that typed the refs (`console_api.py` route docstring; `test_living_loop` uses `OTHER_SEAT`). So this 409 can show one operator refs that a colleague typed, refs the ledger deliberately withholds.

### For this landing: a follow-up, not a blocker

- The echo is **pre-existing**. It is byte-identical on U2g and on main+U2h (driven on both).
- It is **outside the unit's files** (`notify/confession.py` is untouched).
- **U2h narrows it.** Only a `[!-~]{1,64}` ref with no current membership can now reach it; on the base, free text with spaces could too.
- Refusing this landing would leave the exposure exactly where it is.
- Mitigations measured:
  - the audience is an authenticated operator of the same campus;
  - nothing logs it;
  - no web caller of `/confessions` exists (`grep` of `web/src`: none).

It is SECURITY-class in nature, and it should be the next unit, before any console surface calls the confession route.

### The one-line cure

At `confession.py:171`, name the count and not the refs:

```python
f"{len(unresolvable)} of the {len(harmed)} harmed members named have no resolvable membership in "
```

Two witnesses pin the naming and must change with it, in the retire form:
- `test_confession.py:287`: `assertIn(ghost, …)`, whose message reads "a silent drop is exactly what it forbids";
- `:3006` / `:3012`: `said.count(ghost) == 1` and `assertNotIn(ref, said)`.

The count keeps both of their laws:
- the refusal stays loud, the whole confession is refused, and nothing is sealed;
- the dedupe stays observable: `[ghost, ref, ghost]` reads "1 of the 2".

**This is a decision for the orchestrator.** The counted sentence no longer tells the authorizing seat *which* named person has no membership. Whether a console seat may see member refs is the open ruling the ledger flags. A value-free position ("the 2nd ref the correction named") is the middle option.

## Item 4: Tests

These ran from the maker's worktree root with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4479`, one module per process, in the brief's order (`runs/tip/SUMMARY.txt`). Verbatim:

| Module | Ran | Result |
|---|---|---|
| test_tenancy_guard | `Ran 11 tests in 16.324s` | `OK` |
| test_suite_integrity | `Ran 6 tests in 25.016s` | `OK` |
| test_verification | `Ran 20 tests in 19.828s` | `OK` |
| test_assignment | `Ran 28 tests in 16.821s` | `OK` |
| test_console_dispatch | `Ran 22 tests in 17.838s` | `OK` |
| test_console_text_boundary | `Ran 6 tests in 17.362s` | `OK` |
| test_console | `Ran 55 tests in 17.161s` | `OK` |
| test_confession | `Ran 53 tests in 22.426s` | `OK` |
| test_correction | `Ran 7 tests in 16.505s` | `OK` |
| test_reason_visible | `Ran 22 tests in 34.073s` | `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 17.371s` | `OK` |
| test_living_loop | `Ran 18 tests in 24.608s` | `OK` |

- **Counts against door 4472's U2g run.**
  - test_verification 19 → 20, test_console_dispatch 21 → 22 and test_console_text_boundary 5 → 6: the unit's three new witnesses.
  - Every other shared module has the same count.
- **Clean logs.** `grep -E "skipped=|^ERROR:|^FAIL:"` over all twelve logs finds nothing.
- **Supplementary.** test_human_act_actor posts through the changed route: `Ran 10 tests in 16.289s`, `OK`.

### Sabotages

These ran in a scratch worktree at `a2acd700`, not in the maker's worktree, which is read-only. Each was an exact-match edit (`sabotage.py`, one occurrence asserted) and was restored with `git checkout -- <path>`. Each time the check read `porcelain=[]`.

| # | Sabotage | Result (verbatim) |
|---|---|---|
| S1 (brief) | `verification.py:245` quotes `{reason_code!r}` again | test_verification `Ran 20 tests in 16.409s` / `FAILED (failures=1)`: the new witness |
| S2 (brief) | the edge rule dropped (`if not all(re.fullmatch…)` → `if False:`) | test_console_text_boundary `Ran 6 tests in 16.344s` / `FAILED (failures=6)`: A4 ×4 (`200 != 422`), B2 NUL `500 != 422`, and the A2 guard on `CorrectionIn._each_ref_is_a_member_ref` ("no probe reached a refusal"); test_reason_visible `Ran 22 tests in 32.756s` / `FAILED (failures=6)` (`404 != 422`) |
| S3 | the ghost-seat sentence quotes `{ref!r}` | test_console_dispatch `Ran 22 tests in 17.285s` / `FAILED (failures=2)`: assign and reassign |
| S4 | the departed-seat sentence quotes `{ref!r}` | test_console_dispatch `Ran 22 tests in 17.835s` / `FAILED (failures=2)`: assign and reassign |
| S5 | the rule's bound loosened to `{1,200}` | test_console_text_boundary `Ran 6 tests in 16.400s` / `FAILED (failures=1)`: A4's 65-character probe |

**Container.** After every run, `docker ps -a --filter name=spine-intake-test-pg-4479` was empty, and the final check was empty too. Nothing needed `docker rm -f -v`. I touched no other container.

## Item 5: Landing

- **Setup.** `git fetch origin` exited 0, and `origin/main` stayed `1dbe9ab893f93df3f0d1a82ee3f89bd0199f9198`.
- **U2g and U11g are already on main**, as patch-identical cherry-picks. Neither is an ancestor, so they were skipped as the brief directs.
  - `git cherry` marks both `-`.
  - U2g: `git patch-id --stable` gives `f7a55842…` for both `2964a05c` and main's `54963129`.
  - U11g: it gives `b6304a84…` for both `92bed13b` and main's `58181190`.
- **The cherry-pick.** In a scratch worktree at `origin/main`: `git cherry-pick --no-commit a2acd700` exited 0 (`Auto-merging` console_api.py, store.py and test_console_dispatch.py).
  - **No conflict**: 0 conflict markers.
  - 6 files are staged, with numstat identical to the unit's.
- **The combined bytes.**
  - These are identical to the tip: `verification.py`, `test_verification.py`, `test_console_text_boundary.py`, the whole `CorrectionIn…ConfessIn` block, and `_require_operator_exists`.
  - `store.py` differs from the tip only in main's F-008 (A) edit to `acknowledge`.
  - U11g's `console_api.py` edits merged cleanly beside the unit's.
- **Tests on the combined bytes**, verbatim:
  - test_console_text_boundary `Ran 6 tests in 16.251s` `OK`;
  - test_console_dispatch `Ran 23 tests in 17.632s` `OK` (main carries one more test);
  - test_living_loop `Ran 18 tests in 24.223s` `OK`.
  - Supplementary, all `OK`:
    - test_verification `Ran 20 tests in 16.278s`;
    - test_reason_visible `Ran 22 tests in 32.849s`;
    - test_confession `Ran 53 tests in 20.366s`;
    - test_correction `Ran 7 tests in 15.295s`;
    - test_assignment `Ran 28 tests in 15.608s`.
  - The probe on the combined bytes matches the tip, the third echo included (`probe_combined.txt`).
- **Cleanup.** The scratch worktree was reset and removed, as were the base and tip scratch worktrees. `git worktree list | grep 4479` returns nothing.

## Item 6: The maker's claims

| Claim | Result |
|---|---|
| `verification.py` +1/−1: the 409 no longer quotes the code and names the set it read | **Holds.** It names all six codes. Base echo=11, tip echo=none |
| `store.py` changes lines 157 and 164 only, and the ref no longer appears; `assertIn("matches no operator seat")` unchanged | **Holds.** The hunk is exactly those two lines. The assertions sit at `test_console_dispatch.py:719` and `:736` (the brief's ≈:714/:731), unchanged and green |
| `CorrectionIn`: `_refs` replaced by `_each_ref_is_a_member_ref`, 0050's rule, own words, no value | **Holds** (`0050:102–103`; 286/286 equivalence; value-free probes) |
| The 200 element bound is kept: 65–200 gives the rule's words, longer gives `Invalid input.` | **Holds** (200 → rule; 201 and 5000 → `string_too_long`) |
| `storable_text` removed because the regex excludes a NUL or a surrogate | **Holds** (exhaustive over code points; S2 shows the coupling is witnessed) |
| "Every ref is blank" 422 and the silent `named` filter removed; the docstring marks them retired | **Holds.** Both were unreachable (proved above). The first passage carries `~~…~~ — RETIRED`; see A4 for the second |
| Tests +21 / +46 / +23−2; the B2 control moves 200 → 64 with a struck clause | **Holds** |
| "Twelve modules OK" | **Holds.** All twelve re-run green (table above) |
| "Four sabotages red" | **Not reproduced as named.** The maker's four are not listed in the brief or the commit. My five, including the brief's two, all go red |
| Outside the unit (1): the third echo at `confession.py:≈171`, via `str(e)`, email-shaped; only a well-formed ref with no membership can reach it now | **Holds.** Driven: the whole ref is returned; on the base, a spaced display-name ref also reached it. "No membership" means no current, non-superseded row in this tenant |
| Outside the unit (2): `notify/correction.py:≈76–84` still drops blank refs silently for direct callers; the route is its only production caller | **Holds** |
| Commit title "no refusal quotes a caller's word" | **Overclaims app-wide.** It holds for every refusal in the unit's files. It does not hold for the confession 409 (A1), which the maker disclosed. I did not exhaustively trace every other route: an AST map of interpolating `raise`s in `packages/spine` found no other console-body-derived value, but it is a map, not a proof |

## BLOCKING findings

none.

## Advisory

1. **A1. The third echo (item 3).** `notify/confession.py:171` returns operator-typed member refs, which are person-data, in the confession 409 through `console_api.py:2616`. It is pre-existing, outside the unit, unchanged on main, and narrowed by this unit.
   - Recommended as the next unit, with the one-line count cure above plus the two witness retirements (`test_confession.py:287`, `:3006`/`:3012`).
   - Whether the authorizing seat may know *which* ref failed touches the ledger's open "person-data ruling … flagged, not taken". That is the orchestrator's call, and possibly the founder's.
2. **A2. The title overclaims app-wide.** See the claims table.
3. **A3. The act's filter** (`notify/correction.py:76–84`) still silently drops a blank ref among named ones for a direct caller. No production caller can pass one now. Optional: refuse a blank among named at the act too, the route's law, and fix it once where every caller routes through.
4. **A4. Retire-form hygiene in the route docstring** (`console_api.py:2472–2486`).
   - The strike omits the original's "because a caller who named harmed people … routine one" clause. That clause is paraphrased into the new text rather than struck.
   - The 404/409 paragraph ("the blank-reason and empty-harmed arms are refused above") was rewritten in place, not struck.
   - `RETIRED (U2h, …)` carries no date, where the repository's other retire marks do (e.g. `confession.py` "RETIRED 2026-08-25 (the census arc)").

   This is documentation only.
5. **A5. A stale test header.** U2g's `test_console_text_boundary.py` header still says "Each field now carries `session.storable_text`, the one rule". That is no longer true of `harmed_recipients`. Documentation only.
6. **A6. The refusal does not say which element failed**, because the handler keeps only loc `["body"]`. A value-free position ("ref 3 of 5") would make a long list fixable. There is no console caller today. Optional.
7. **A7. Two messages for one rule.** 65–200 characters get the rule's words; 201 and over get `Invalid input.`, because the element's `max_length=200` fires first. Both are value-free, so this is cosmetic. Optional: drop the element bound (the regex fails fast after 64 characters and refuses a surrogate anyway) or set it to 64.

## Could not verify

- The maker's own four sabotages, which are not enumerated. I drove five of my own instead.
- No uvicorn process was run. "Logs" means in-process log records captured at DEBUG on every logger. FastAPI does not log an `HTTPException` detail, but the access log under uvicorn was not measured.
- The Python/PostgreSQL regex equivalence was measured on this container's UTF8 / `en_US.utf8` only, not on another encoding or collation.
- Whether a future console surface will render the confession 409. No web caller exists today.

## Deviations from the brief

- **Where the sabotages ran.** They ran in my scratch worktree of the tip, not "in place" in the maker's worktree, because the brief marks that one read-only. Restoration and the porcelain checks were done there. The maker's worktree served only as a read-only import root and run root, and its porcelain and ignored set are unchanged.
- **The fetch.** `git fetch origin` ran under item 5's explicit "fetch first", despite the general "No network" wall. It is read-only toward the remote, and `origin/main` did not move.
- **Extra runs.** I ran more than the brief listed:
  - test_human_act_actor on the tip;
  - five supplementary modules on the combined bytes;
  - three extra sabotages (S3–S5);
  - the base and combined probes;
  - the regex equivalence.
- **Committed markers in logs.** The S1, S3 and S4 failure logs print pieces of the repository's own committed fictional test markers. They are not door markers, keys or person-data. The logs were left as they are, and the markers are not quoted here.

## Cost

- **Agents.** One agent, this one. I spawned none and delegated nothing.
- **Context.** About 280k tokens.
- **Test-module processes: 27.**
  - 12 on the tip, plus 1 supplementary;
  - 6 under sabotage: S1 1, S2 2, S3 1, S4 1, S5 1;
  - 8 on the combined bytes: 3 required and 5 supplementary.
- **Probes.** 4 DB-backed probe runs: tip, base, combined, and the regex equivalence.
- **Wall time.** About 40 minutes.

SAFE
