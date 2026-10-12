*Saved verbatim by the orchestrating hand from worker 4993's structured hand-back through the Workflow runner (DOOR-J6-b, the ruling-64(b) vantage; run wf_0970af78-53a, agent abc60d86d8c0b44c9; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 17:08 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4993: ruling 64(b) third vantage over J6 (`claude/j6-held-card-4956` at `4d211a9fa`, judged as the delta over EM-1's `df4ffa791`)

Worker 4993. I built none of this. Report-only: I made no edit in the subject worktree, no commit, no push, no fetch and no pull request.

## Opening: what I read, what I ran, and the state before and after

**Clock** (`date`): started Sun Oct 11 16:14:32 IST 2026, finished 17:06:12 IST.

**Subject state**
- HEAD: `4d211a9fa840c2168d3b50a67db7bebab8caba87` before and after (`git -C … rev-parse HEAD`).
- Porcelain lines: **0 before, 0 after** (`git -C … status --porcelain | wc -l`).
- Delta: `git log --oneline df4ffa791..4d211a9fa` lists six commits: `a13e487fd`, `955afe89b`, `421f0e0d7`, `d06b31910`, `c45e7c600`, `4d211a9fa`.

**Docker**
- `docker info` returned ServerVersion 29.8.2, MemTotal 16482107392 bytes, NCPU 10.
- Containers whose name carries 4993: 0 at the start. `test_stale_clock` leaked one: after it exited 0, `docker ps -a --filter name=4993` printed `spine-intake-test-pg-4993 Up 39 seconds`. I removed it with `docker rm -f -v spine-intake-test-pg-4993`.
- **Count at the end: 0** (`docker ps -a --filter name=4993 --format '{{.Names}}' | wc -l` → `0`). I touched no other worker's container.

**What I read**
- The maker's report (a claim).
- `exchange/THE_HANDOFF.md` §8.
- Ruling 64's text (`exchange/RULINGS_2026-09-24.md` §64).
- The full diff of all 11 changed files.
- `api/app.py::deflection_rendered`.
- `escalation.py` (`open_task`, `_open`, `resolve_stale_task`).
- `intake/intake.py`'s overlay assignment.
- 0115's `stale_blocks_terminals`.
- 0078's channel vocabulary.
- 0127's `batch_limit`.

**Exports**
- `git archive` of `4d211a9fa` and of `df4ffa791`, with pathspec exclusions `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`. The walled paths never left git.
- `tar -tf … | grep -c -E '^sheets/|^exchange/founder-lane/|^exchange/sealed-lane/|DOSSIER|^crucible/ANSWERS|(^|/)\.env$'` returned `0` for both archives.
- All sabotages were made in the tip export, and each file was restored from the archive before the next sabotage.
- Scratch lived only under `/private/tmp/claude-501/4993/` and is deleted (`ls` → `No such file or directory`).

**My slips, disclosed**
1. I launched my first `test_overlay_release` run on the subject as `cd "<subject>" && PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4993 PYTHONPATH=… python3 -P -m unittest …`. That is a `cd` inside a command chain, which the brief forbids. The `cd` took (the `&&` guards it). Every later run used a five-line runner that sets the working directory in Python (`os.chdir`, then `runpy.run_module("unittest")`), so no shell `cd`.
2. My first probe run exposed three borrowed TestCase classes at module level, so unittest also re-ran 9 of `test_overlay_release`'s tests inside the export (`Ran 12`, with the same single I4b failure). I fixed it before any sabotage run. Neither slip touched the subject.

**The answer to ruling 64(b), in short**
- **Removed:** none.
- **Weakened by bytes:** none. Python: 14 base `def test*` methods, 0 changed, 0 removed, 3 added. TSX: two base `expect(` statements re-pinned (the maker's strings confirmed verbatim), 0 removed, 8 added.
- **Silently changed in meaning: yes.** The bytes did not move, but four base legs now pass only because their cards are younger than `UNRENDERED_MINUTES`; set the clock to 0 and they redden (drive (a)). Entry 32 says "No Python base assertion moved", which is true of the bytes and silent on this.
- **Can the new checks be bypassed: yes, in three places, each driven.**
  - Pass 1c's `NOT EXISTS episode` clause: the maker disclosed this gap, and I confirm it and show the starvation.
  - The attempt reset of the claimed owner's clock: undisclosed.
  - Both `member_web` clauses (pass 1c's and `web_unrendered`'s): undisclosed.

  With each of these removed, every shipped witness in `test_overlay_release` stays green except the base's I4b.
- **Product behaviour:** correct in every drive I made. I found no behaviour or security defect. Under the brief's rule ("Only a behaviour or security finding blocks") the coverage findings go under Advisory. Whether to cure them before landing is the orchestrator's decision.

### (1) The enumeration

**Python** (`packages/spine/tests/test_overlay_release.py`, `df4ffa791` → `4d211a9fa`)
- **Definition:**
  - An assert*/fail* call is an `ast.Call` whose function is an `Attribute` or `Name` whose name begins with `assert` or `fail`.
  - Calls are collected by `ast.walk` over each `FunctionDef`/`AsyncFunctionDef` that is a direct child of the module or of a module-level class.
  - A def whose name begins `test` is a test method; any other def is a helper.
  - Each call is rendered by `ast.unparse` and compared as a `Counter` per (class, def).
- **Test methods:** base 14, tip 17. Same multiset 14, changed 0, removed 0, added 3:
  - `test_a_WEB_card_whose_page_NEVER_CONFIRMED…` (W-J6-1): 22 calls
  - `test_a_LATE_render_after_the_MANUAL_episode…` (W-J6-2): 10 calls
  - `test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE` (W-J6-3): 9 calls

  Check calls inside test methods: **137 → 178** (+41 = 22 + 10 + 9).
- **Helpers:** base 13, tip 19. Same 13, changed 0, removed 0, added 6: `setUpClass` 0, `_web` 3, `_age` 0, `_staged` 0, `_clock_tasks` 0, `_claim` 2. Helper check calls: **2 → 7**.
- **Diff shape:** a single hunk, `@@ -938,2 +938,319 @@`, appended after the last base class. numstat `317 0`.
- A grep of the added lines in both test files for `skip|expectedFailure|.only(|todo|xit(|xdescribe|unittest.mock|patch(` hit one line, a comment: `# no skip. Fictional campuses, handles and wording only.`

**TSX** (`web/src/console/Holds.test.tsx`, by text)
- **Definition:** a statement is a non-comment line containing `expect(`, joined with the following lines while its parentheses are unbalanced or the next line begins with `.` or `+`, then whitespace-collapsed and compared as a `Counter`.
- **Counts:** base **80**, tip **88**. 2 statements are in the base and not the tip; 10 are in the tip and not the base (the 2 replacements plus 8 new). 80 − 2 + 10 = 88.
- `it(` lines: 27 → 29.
- The two changed statements, verbatim after whitespace collapse:
  - `expect(container.textContent) .toContain('has not been rendered to the person yet')` → `expect(container.textContent) .toContain('The page has not confirmed the guidance')`
  - `expect(container.textContent) .toContain('this row will offer its act once the member surface ' + 'records the attempt')` → `expect(container.textContent) .toContain('after 2 minutes a named human may record their own ' + 'attempt here')`
- Both match the maker's report and entry 32 exactly. Each case's companion assertion is unchanged and still present: `.signhold` is null, and `.not.toContain('this row clears when')`.

### (2) Bypass drives (tip export; module `test_overlay_release` unless named)

**(a) `UNRENDERED_MINUTES`**

`= 0`: `Ran 17 tests in 230.475s`, `FAILED (failures=4)`. Ids are shortened by me.
- W-J6-1, line 1077: `Lists differ: ['ef15e1b4-…', 'd53f00c3-…'] != ['ef15e1b4-…']`
- W1 (`test_A_PERSON_WHO_TEXTS_A_DANGER_WORD…`): `Lists differ: ['c69a7007-…', '694faea1-…'] != ['c69a7007-…']`
- W2 (`test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN`): `WITNESS: the taken set is ['a_danger_sms', 'b_mixed']`
- W-I1: `200 != 409 : b mixed`. It stops at I2, before I4b.
- Green: W-J6-2 and W-J6-3.

`= 10_000`: `Ran 17 tests in 107.990s`, `FAILED (failures=4)`.
- W-J6-3, line 1226: `None != 'manual_required'`
- W-J6-2, line 1167: `Tuples differ: (None, None) != ('manual_required', 'no_compatible_predecessor')`
- W-J6-1, line 1077: `Lists differ: [] != ['41db00c9-…']`
- W-I1: `409 != 422 : I4b`. This is the base ceiling and is unchanged.

**(b) Pass 1c's `NOT EXISTS emergency_handoffs` clause removed** (only 1c's; the same text in passes 1 and 1b was left)
- The module ran `Ran 17 tests in 211.067s`, `FAILED (failures=1)`, and the one failure is I4b. **Nothing else reddens.**
- My starvation probe used 21 `engaged` cards, each with one `member_web` report, as direct rows, backdated 3 minutes, `created_at` strictly increasing (`true`).
  - On the real tip: beat 1 took 20 (the oldest twenty: `true`); beat 2 took **21**.
  - Under the sabotage: beat 1 took 20; beat 2 took **20**. The 21st person is never taken.
- Pass 1b has W3 (the twenty-first card) for exactly this failure; pass 1c has no counterpart. The maker's hedge is confirmed as written: "No witness covers starvation of pass 1c's `NOT EXISTS episode` clause."

**(c) The three-attempt limit**
- `LIMIT %s` dropped, with its parameter: `Ran 17 tests in 297.531s`, `FAILED (failures=2)`.
  - W-J6-3, line 1241: `Lists differ: [] != ['handoff_unconfirmed']`
  - The other failure is I4b.
- My extension of (c): `HANDOFF_ATTEMPTS_PER_RUNG = 0`, so no attempt ever resets the clock and it runs 2 minutes from the claim. W-J6-3 alone: `Ran 1 test in 166.127s`, `OK`. **W-J6-3 does not witness that an attempt resets the cadence.** It witnesses only that a fourth attempt does not.

**(d) Pass 1c and the act on cards that are not never-rendered web cards**

Real tip, seven `engaged` cards on one isolated campus, all backdated 3 minutes, one beat:

| card | episode after the beat | act |
|---|---|---|
| web, never rendered | `manual_required` / `no_compatible_predecessor` / `discovery_only` | 200 |
| report-less | none | 409 |
| `operator_console` | none | 409 |
| `campus_email` | none | 409 |
| mixed sms + web | manual (by design, per the maker's comment) | 200 |
| web with a `human_recorded` row staged by direct insert, overlay left `engaged` | **none** | 200 (`web_unrendered`'s surface clause is narrower, by design) |
| web with `redirect.deflection_sealed` staged, overlay `engaged` (the pre-M5a shape) | manual | 200 |

- The 409 sentence: "a contact attempt is recorded here only for a card whose every report arrived by text, or a web report whose page never confirmed the guidance, and this card holds no report, or its page confirmed the guidance — a rendered web report's contact attempt is the member surface's rendered deflection, not a recorded one".
- **Answer: no.** Pass 1c paged no card without a `member_web` report and no card with an attempt already staged.
- Bypass check: I dropped both `member_web` `EXISTS` clauses (pass 1c's and `web_unrendered`'s) in one run.
  - The module ran `Ran 17 tests in 320.803s`, `FAILED (failures=1)`: I4b only.
  - The same probe under that sabotage: the report-less, `operator_console` and `campus_email` cards were each given a manual episode, and each act returned 200 and moved the overlay to `contact_attempted`.
  - Both clauses carry weight, and no witness holds either.

**(e) The `sweep_stale` arm across sweeps** (isolated campus, old web card, a claimed manual episode)
- After every attempt was more than 2 minutes old: beat A → `["handoff_unconfirmed"]`; beat B → `["handoff_unconfirmed"]`. One task.
- Then a named human answered it (`resolve_stale_task`), and the next beat produced `[["handoff_unconfirmed", true], ["handoff_unconfirmed", false]]`. That is **two tasks for one episode**, and both `report.stale_escalated` seals name episode `8e09673b-…`.
- So there is never a duplicate while one task is open: `open_task`'s `ON CONFLICT (tenant_id, card_id, kind) WHERE resolved_at IS NULL DO NOTHING`. Episodes are unique per card (`_discover`'s `ON CONFLICT (tenant_id,card_id)`), so that per-card bound is also a per-episode bound.
- A second task opens on the first sweep after a human answers the first, because the cadence stays spent.

**(f) A second seat on the same card**
- `dean-rivera` recorded an attempt: `200 {"overlay": "contact_attempted", "by": "dean-rivera"}`.
- 40 s later `fictional-second-seat` recorded one: `200 {"overlay": "contact_attempted", "by": "fictional-second-seat"}`. That operator is a row I inserted in the isolated campus, copying the fixture's hash.
- Staged `by` values: `["dean-rivera", "fictional-second-seat"]`.
- The product seals every attempt in its own name, and only the first moves the overlay.
- When only the owner's attempt was more than 2 minutes old and the second seat's was still fresh (`true`), a beat opened **no** task. The second seat's attempt reset the claimed owner's clock.

### (3) Entry 32's counts, by my definitions

- **"27 base methods, 0 changed, 0 removed"** holds only if "methods" means every def at class or module level: 27 = 14 test methods + 13 helpers. Counting nested functions gives 28 (it adds `refuses` inside W-I1). Counting `def test*` gives **14** base and 17 tip.
- Under my assert-multiset definition: 0 changed and 0 removed, for both tests and helpers.
- **"two base assertions"** in `Holds.test.tsx`: confirmed. 2 of 80 base `expect(` statements changed, 8 added, 88 at the tip.
- **"J6-H1 and J6-H2"**: confirmed as two new `it(` cases (27 → 29).

### (4) Modules (subject worktree, `SPINE_TEST_WORKER=4993`, one module per call)

- **`test_overlay_release`:** `Ran 17 tests in 205.009s`, `FAILED (failures=1)`. The one failure is W-I1 (`test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT`) with `AssertionError: 409 != 422 : I4b` at line 936.
  - **It is on the base.** The `df4ffa791` export, running W-I1 alone, gave the same `AssertionError: 409 != 422 : I4b` at line 936, `Ran 1 test in 20.528s`, `FAILED (failures=1)`.
  - PII-1's `f05c1bc6b` is not an ancestor of `df4ffa791` (`git merge-base --is-ancestor` exit 1).
- **`test_stale_clock`:** `Ran 21 tests in 35.129s`, `OK`. It leaked its container, which I removed as stated in the opening.
- **`test_suite_integrity`:** `Ran 6 tests in 44.272s`, `OK`.

**Other maker claims I checked against the bytes**
- All 11 numstat rows match.
- All 11 sha256 16-hex prefixes match.
- The register ends at entry 24 at the base and at 31 on local `main` (not fetched).
- `exchange/PROVISIONAL_SETTINGS.md` is absent at `df4ffa791`. Main's file is 193 lines with prefix `04714312`, and the tip file's first 193 lines are byte-identical to it (`cmp` exit 0).

## BLOCKING

**None.**

## Advisory

- **A1. The new checks can be bypassed in three places, and two of them are undisclosed.** Each sabotage below leaves `test_overlay_release` green apart from the base's I4b.
  - Pass 1c's `NOT EXISTS episode` clause, drive (b): the 21st old web card is starved (20 → 20). Pass 1b has W3 for this; pass 1c has nothing like it.
  - The attempt reset, drive (c), with `HANDOFF_ATTEMPTS_PER_RUNG = 0`. W-J6-3's own failure mode ("or the clock fires before the owner had their two minutes") is not held for an attempt made after the claim: a beat after claim + 2 min but before attempt + 2 min would catch it.
  - The `member_web` `EXISTS` in pass 1c and in `web_unrendered`, drive (d): old report-less, `operator_console` and `campus_email` cards would be paged and would take a human's recorded attempt. The real code refuses them, as driven.
  - The cure is the orchestrator's to dispatch: three witnesses, each red under its own sabotage.
- **A2. Four base legs changed meaning without any change to their bytes, and entry 32 does not record it.** Each now passes only because its card is younger than `UNRENDERED_MINUTES`; set the clock to 0 and they redden.
  - W1 (its web card).
  - W2 (`b_mixed`).
  - W-I1's I2 `b mixed`, and `d web` by construction: same young card, same `409`-only assertion. It also lost the report-less card's protection on the new path, as A1's third sabotage shows.
  - They also gain a latent timing dependence: more than 2 minutes between card creation and the leg would turn them 200.
  - The maker's own σ4 row (`W-I1 200 != 409 : b mixed`) shows the maker knew. Entry 32's "No Python base assertion moved" is true of the bytes and silent on the meaning.
- **A3. Entry 32's "27 base methods" does not say how methods were counted.**
  - Under `def test*` the count is 14; 27 is 14 tests plus 13 helpers.
  - The register should name its count.
- **A4. A web card in the pre-M5a shape is treated as never rendered.** That shape is `deflection_sealed` staged with the overlay still `engaged`.
  - Drive (d): pass 1c takes it as manual and the act accepts a recorded attempt.
  - `api/app.py`'s own comment says such a card "sits at `engaged` and advances the next time the surface re-confirms; there is no backfill".
  - Both predicates read only `redirect.contact_attempted`, never `deflection_sealed`.
  - The error points toward the person, and only cards sealed before M5a can have this shape.
- **A5. Answering the handoff task does not stick while the cadence is spent.** Drive (e): a second `handoff_unconfirmed` task, with a second seal, opens for the same episode on the first sweep after a named human resolves the first.
  - This matches how the engine's other arms behave.
  - After the third attempt, only a re-claim, a confirmation or the hold ending stops it.
- **A6. Any human's attempt resets the claimed owner's clock and counts toward the three.** Drive (f).
  - The bytes say "human-recorded attempts", not the owner's, so code and comment agree.
  - I have not established whether ruling 189's "2 min per contact, 3 attempts" is meant per owner. No witness holds either reading.
- **A7. The `engaged` row now makes a promise to cards it cannot keep.** For a card that is neither texted nor web (report-less, or another channel), the row says "after 2 minutes a named human may record their own attempt here".
  - The act refuses those cards with 409 at any age (drive (d)), and `attempt_open` stays false, so the row never offers the act.
  - It is marked DRAFT for the design round.
  - `intake.py` sets `overlay='engaged'` on a tripwire hit for any channel. A literal grep found no product producer of the five other channels, but grep is weak evidence of absence.
  - The "2 minutes" is also typed into `Holds.tsx` with no witness tying it to `UNRENDERED_MINUTES`. The maker's `ponytail:` comment discloses this.
- **A8. Claimed-only scope of the new clock (from reading, not driven).** The arm keys on the newest `owner_claimed` fact.
  - A `manual_required` episode whose `owner_operator_id` came from the artifact, with no claim fact, reads `greatest(NULL, NULL)` and is silently outside the clock.
  - `test_governed_handoff.py` builds such an episode (`initial['owner_operator_id']` equals the artifact owner, then `manual_required`/`owner_unavailable`).
  - The comment's sentence "An unclaimed manual episode is pass 5's page" covers only the unowned case.
- **A9. Pass 1c's oldest-first order works but nothing holds it.** On the real code my probe took the oldest twenty first, but pass 1c has no counterpart to W-E28. I ran no `DESC` sabotage.
- **A10. The maker's σ2 row may be incomplete.** It lists W-J6-1, W1 and C-W3. My clock-0 drive (σ2 and σ4 together) also reddened W2, by pass 1c taking `b_mixed`. I did not run σ2 alone.

## Could not verify

- **The web suite:** not run (no `node_modules`, and the brief forbids installing). The maker's hedge travels verbatim: "I did not run the vitest file: the brief allowed no web run and the worktree has no `node_modules`. The two re-pins and the new J6-H1 and J6-H2 cases are unmeasured." My TSX findings are by text only.
- **Modules not named in the brief, so not run:** `test_governed_handoff` (where C-W3 lives), `test_deflection_channel`, `test_journey_1_member_reports`, `test_living_loop`, `test_console_*`, `test_tenancy_guard`.
- **The red at `df4ffa79`:** I did not re-run the maker's red-first on base bytes. My `UNRENDERED_MINUTES = 10_000` drive, on tip bytes, reproduced the same three messages. That supports the shape of the red but is not the base run.
- **Sabotages not re-driven one at a time:** σ1, σ3, σ4, σd, σf1 and σf2. σf3 is my drive (c); clock 0 combines σ2 and σ4.
- **Other maker claims not checked:** the `stranger_sources.json` pin mismatch, and the after-hours paging of a `handoff_unconfirmed` task.
- **Rulings:** I did not read ruling 246's or ruling 189's full text. A6 and A7 do not judge intent.
- **Python version:** every run was local `python3`. The deprecation warning's path reads `Library/Python/3.14`; I did not print the version separately. CI runs 3.12, and I have no CI evidence.

SAFE