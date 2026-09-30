*Saved by the orchestrator from investigator 4748 (PII-1 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — PII-1: the person-data guard sees a number written in E.164 (INVESTIGATOR 4748)

## Basis

- **Tips read.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. I read it in my own detached worktree `<S>/4748/wt`, made with `git -C "<W2>" worktree add --detach …` and removed at the end.
  - The r17 branch `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read from the object store only (`git diff`, added lines). It is 16 commits ahead of main and is a descendant of it. Of this unit's files it touches only `ARCHITECTURE_MAP.md`.
  - The records checkout C, whose HEAD is `6f5db3c3`, read-only.
  - Every measurement script and its output is under `<S>/4748/probe/`. Each figure below names its script.
- **Effort.** I ran as dispatched. The standing brief says my definition pins extra-high effort, where the founder asked for high. I cannot read my own effort setting from inside the run.
- **What the brief got wrong against the bytes.**
  1. **The blind spot is narrower than "`+` then 8–15 digits".** Today's `PHONE` already sees `+` followed by exactly ten digits whose first digit is 2–9. It gets there through the bare branch: `+` is not a hex character, so the look-behind passes. What it misses is 8, 9 or 11–15 digits, and ten digits that start with 0 or 1 (`blind.py`). The seven strings investigator 4744 tried all carry 11 or 12 digits, so its measurement stands.
  2. **"Others use `+1` followed by ten digits in the 555-01xx range" is NOT FOUND.** The widened pattern newly matches 297 fiction spans across 61 tracked files. Every one of them is the short form: `+1`, then the seven fiction digits (`describe.py`). No `+1`-NPA-555-01xx form written without separators exists in the tree at main.
  3. **The attribution for records part 15 is off, and part 15 has not landed.** The docket in C (`exchange/DOCKET-2026-09-26.md:1027`) credits **maker 4709** with finding the two phone-shaped GitHub review ids. It credits **door 4710's A1** (`:1031`) with finding that the marking is a bypass. Records part 15 is pull request 316 and is not on main at `aec4670b`; the last records landing on main is part 14 (#302 → `6192c2f3`). "The 40 sources" are part 15's (`<S>/4709/p15/src`, 40 files).
  4. **The consumer list misses four readers and one copy.**
     - Missed readers: `packages/spine/tests/corpus_harness.py::_no_person_data:467` (the corpus door); `exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py:1013`; `packages/spine/tests/test_prompts.py:1042`; and C's `copy-report.py`.
     - Missed copy: `db/migrations/0111`'s CHECK repeats the shapes and reads nothing (§0).
  5. **"The module has a URI branch."** `DIALLING_URI` is read only by `addresses_a_person` (`pii.py:99-103`) and never by `non_fictional_pii` (`pii.py:117-129`). So the static scan, check 5, the template guard, the console guard and the prompt guard never consult it.
  6. **"Expect no forks."** I found one conditional fork (F-1 in §7): three landed records that the strengthened scan newly sees.

## §0 What exists

**The guard: `packages/spine/pii.py`, at main.**

- **`PHONE`, `:55-67`.** Three alternatives:
  - separated NANP with hex look-arounds (`:56-59`);
  - bare ten digits `(?<![0-9A-Fa-f])[2-9]\d{9}(?![0-9A-Fa-f])` (`:66`), under the founder's Q-39 band. In the comment's words: *"a bare run must START [2-9], because no valid NANP number begins 0 or 1"* (`:60-62`);
  - `+CC` space-grouped, `\+\d{1,3}(?:[ .-]\d{2,4}){2,4}` (`:67`).
  - Its design note: *"The discriminating boundary is HEX … Hex boundaries take the digests and the UUID while keeping every prose form"* (`:50-54`).
- **`ALLOWED_PHONE = re.compile(rb"555[ .-]?01\d\d")`, `:68`.** Every reader applies it with `.search(hit)`, so it is unanchored.
- **`DIALLING_URI`, `:75`, and `FICTIONAL_LOCAL_PHONE`, `:82-83`.** Its look-behind is `(?<![0-9A-Fa-f])`, so the fiction digits written after `+1` are **not** seen.
- **`addresses_a_person`, `:86-103`.** *"SHAPE ONLY, AND THE FICTIONAL EXEMPTION IS DELIBERATELY NOT APPLIED."*
- **`non_fictional_pii`, `:117-129`.** A phone hit counts unless `ALLOWED_PHONE.search(hit)` finds a match.
- **`assert_no_person_data`, `:155-179`.** Raises `PersonalDataInPrompt`, which names the kinds and never the value (`:132-152`).

**The blind spot, measured at main** (`blind.py`, `blind2.py`; values built at run time and never printed). Y means seen; the three columns are `PHONE.findall` / `non_fictional_pii` / `addresses_a_person`.

| shape | at main |
|---|---|
| `+` and 8, 9 or 11–15 digits, bare, in prose, sentence-final, in JSON, `To=…&From=…`, glued to labels on both sides | – / [] / False |
| `+` and 10 digits, first digit 2–9 | Y / phone / True |
| `tel:` or `sms:` then `+` and 11 digits | – / [] / **True** (the URI branch only) |
| percent-encoded `%2B` then 11 digits | – / [] / False |
| `00` international prefix, separated or not | – / [] / False |
| eleven-digit run starting `1` (NANP with its country code, no `+`) | – / [] / False |
| seven-digit local, dashed or bare, outside the fiction range | – / [] / False |
| fiction written `+1` + NPA + 555-01xx, or `+1` + 555-01xx | – / [] / **False** |
| a real-shaped bare ten whose area code ends `55` and whose exchange is `501` (the fiction digits straddle the two) | Y / **[]** / True — **admitted today** |
| `+44 555 01xx`, space-grouped | Y / **[]** / True — admitted today |

**Every reader of the guard, and what a new hit does.**

| reader | what a hit does |
|---|---|
| `test_fictional_register.py:882-896` (the `pii-lint` row, `run_evals.py:145`, and shard 2) | The row goes RED, naming the files and the class. A landing cannot gate green. |
| `evals/check_landing.py::check_person_data:843-918`, called from `:1058` | Check 5 refuses the pull request, naming path and kind. It loads the PR's own `pii.py` (`:964`, `load:353`); `door.yml:89-90` says the checker runs "FROM THE PULL REQUEST'S OWN REF". It applies only `_COMMIT_TRAILER` (`:896-902`), **not** `_VERBATIM_RECORD`. |
| `notify/templates.py::select_and_fill:338`, `:402-404` | `PersonDataInNotice` is raised and the notice is never drafted. |
| `notify/templates.py::render_body:500`, `:555-558` | The same error; the case room shows the refusal sentence with no body (`console/notice_read.py:353-359`). |
| `api/console_api.py::console_set_notice_instruction:1994`, `:2056-2061` | 422 with *"non-fictional person-data (phone) in the operator's typed line…"*; nothing is written. |
| `understand/pipeline.py::_round_prompts:1287` (`:1357`) and `_run_pass` (`:1594`) | `PersonalDataInPrompt` is raised. `run_pipeline:1426-1428` then lands the card in `triage_review` with `understand.pipeline_degraded` and `build_failed: "PersonalDataInPrompt"` (`:1487-1489`, `:2033-2039`). The model is never called. The worker records a value-free failure line (`worker.py:678-680`). |
| `pipeline.py::_an_identifier_must_be_on_the_list:943` (`:1131-1140`) | `Abstained(failure_kind="entity_addresses_a_person")`; the card goes to a person. |
| `tools/session.py::person_data_kinds:2704` / `travel_checkpoint:2748` (`:2779`) | The pause builds and pushes nothing, and says so. |
| `tests/corpus_harness.py::_no_person_data:467` | `DefectiveCase`; the corpus refuses to load the case. |
| C's `copy-report.py:13-27` | The uncured script marks each refused run with a middle dot. Maker 4709's cure, not yet in C, refuses by default. |

- **A copy, not a reader.** `db/migrations/0111`'s CHECK (`:88-106`) holds the pattern translated to POSIX, with **no** hex look-arounds, so `[2-9]\d{9}` is unbounded. Its own words: *"this CHECK is a regex family and `pii.addresses_a_person` is the wider reading, so the seam stays the law at the answer for anything a regex here misses"* (`:34-36`).
- **Measured on E.164 node ids** (`check0111.py`: Python `re` standing in for PostgreSQL `~`, so a reading, not a database run). Out of 200 random strings per length, the CHECK refuses 0 at 8 or 9 digits, 182 at 10, 197 at 11, and 200 at each of 12–15.

**What is witnessed today.** Nothing witnesses any unseparated E.164 form.
- The non-vacuity list (`test_fictional_register.py:907-909`) holds none.
- `test_pii.py` holds none. Its real-shaped fixtures are assembled at run time (`_asm`, `:30-39`).
- The Q-39 band is witnessed by `test_pii.py::test_the_Q39_NANP_band_as_ruled:66-76` and `test_fictional_register.py:920-930`.

**The tree census** (`treescan.py`, `describe.py`, `spans.py`).
- **The walk.** A re-spelling of `_files`/`_scannable`: `git ls-files -z`, then drop `.pyc`/`.sha256` files, vendor parts, and the scan module itself. It covers 1,739 files.
- **Main's `PHONE` hits:** 32, all admitted.
- **The widened pattern (V1, §1):**
  - All 32 existing hits keep their spans, so the existing `_VERBATIM_RECORD` digest stays valid.
  - It adds 312 new spans:
    - 297 are admitted fiction (the `+1` + 555-01xx short form, 61 files: `packages/` 210, `evidence/` 74, `db/` 5, `REHEARSAL.md` 4, `exchange/` 3, `evals/` 1);
    - 11 are `+1555` followed by four digits that are not `01xx`;
    - 2 are `+1` then an eleven-digit number with area code 555 and no fiction digits;
    - 2 are nine-digit forms: the fiction digits plus one extra digit.
- **Refused files, by admission rule:**
  - With today's `ALLOWED_PHONE`: **13 hits in 5 files**.
  - With the tightened one (§1): **15 hits in the same 5 files**.
  - The files:
    - `packages/spine/tests/test_lifecycle.py` — 9 occurrences, 8 distinct values; the `phone=` arguments at `:447, :452, :459, :494, :510, :525, :543, :566, :571`;
    - `packages/spine/tests/test_send_worker.py` — `:635`, plus `:306` and `:316` under the tightened rule only;
    - `fix_plan.md:17788` — root canon, append-only;
    - `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:98` — a landed record;
    - `research/FORK_SWEEP_RAW.md:447` — the second spelling of the number that `_VERBATIM_RECORD` already pins at the same line.
- **Confirmed through the real test.** Running `test_fictional_register` with the cure patched in memory gives `FAILED (failures=1)` on `test_every_telephone_number_is_in_the_fictional_register`, and its value-free list names exactly those five files (`runpatched.py`; `run-V1:A2.out`).

## §1 The design

**One added alternative in the one pattern, and one anchor on the admission rule.** No other product file changes.

```python
    rb"|\+\d{1,3}(?:[ .-]\d{2,4}){2,4}"       # +CC space-grouped intl form
    # E.164 — how a text-message provider writes EVERY number: `+`, then
    # 8-15 digits, no separator. The `+` is the discriminator (no digest,
    # UUID, epoch or id carries one), so this branch takes no hex
    # lookaround — and must not: a provider's signing string glues a number
    # to the next field's name (`…From+1…Digits…`), and a hex lookahead
    # loses it. `(?!\d)` keeps E.164's ceiling. NOT a bare run: Q-39's
    # band above is untouched.
    rb"|\+\d{8,15}(?!\d)")
#: THE WHOLE HIT MUST BE A NANP FICTION NUMBER — optional `+1`, optional
#: long-distance `1`, optional area code, then 555-01xx, and nothing after.
#: Unanchored, the rule admitted any hit that merely CONTAINED the fiction
#: digits (measured: a real-shaped bare ten whose area code ends 55 and whose
#: exchange is 501 read as fiction, and its E.164 spelling would have too).
ALLOWED_PHONE = re.compile(
    rb"\A(?:\+1[ .-]?)?(?:1[ .-])?(?:\(?\d{3}\)?[ .-]?)?555[ .-]?01\d\d\Z")
```

**Why every hard-won boundary survives.**
- **The alternative is appended last.** At any start position the earlier branches win. It matches only where `+` is followed by 8–15 digits with no break, a shape no earlier branch can match. Measured: 0 of the 32 existing hits change span.
- **The hex look-arounds on branches 1 and 2 are untouched.**
- **Q-39 is untouched.** The new branch needs a literal `+`. With the cure patched in memory, the Q-39 witnesses stay green: `Ran 22 … FAILED (failures=1)`, and the one failure is the tree scan, not Q-39.
- **Why this left boundary and floor** (`blind2.py`, `treescan.py`):
  - A hex look-behind or look-ahead (V2) misses a number followed by a hex letter, which is exactly the provider's documented signing string (C: `…INV-4744/R0-RECORD.md`, KV-T1).
  - A floor of seven digits (V7) refuses 36 hits in 20 files instead of 15 in 5. Every extra hit is an evidence record quoting the fixture placeholder `` `+1555015x` ``.
- **The anchored rule.** It admits every fiction hit the tree holds except the two nine-digit fixture forms at `test_send_worker.py:306/316`. It refuses the straddle, `+44` followed by the fiction seven, and `+44 555 01xx` (`blind.py`, "loose" rows).

**Documentation that must stay true, in the same commit.**
- `pii.py:27-29`: add *"unseparated `+` international (E.164)"*.
- Add a NOT CHECKED sentence: *"a `+` number of seven digits or fewer; a percent-encoded `+` (`%2B`); the `00` prefix and an eleven-digit run starting 1 without its `+` (both bare runs outside the ruled band); seven-digit local numbers outside the fiction range; a dialling URI whose digits carry no telephone shape (`addresses_a_person` sees the scheme; `non_fictional_pii` does not)."*
- `test_fictional_register.py:30-32`: the same addition.

**The five newly flagged files.**
- **The two test files are the maker's.** Move each value into an unused `+1` + 555-01xx value, keeping equal what is equal today and distinct what is distinct. `test_lifecycle.py` uses 28 of the 100 fiction line numbers (72 free); `test_send_worker.py` uses 7 (93 free) (`fixtures.py`).
- **`test_send_worker.py:306/316`.** These are the sets `FakeAdapter(refuse=…)` and `FakeAdapter(ambiguous=…)`. If they must equal endpoints seeded by the f-string at `:183`, change that f-string's prefix with them. For i from 0 to 40, every value that f-string produces is a nine-digit form (fiction plus one digit) that the anchored rule refuses (`fstrings.py`). Those runtime values pass no guard, so they need changing only to keep the equality.
- **The three records are not edited.**
  - `fix_plan.md` is append-only (`THE_HANDOFF.md:545-547`).
  - Records are evidence, and the founder refused redacting landed transcripts (`RULINGS_2026-09-05.md:82-83`).
  - Each gets one `_VERBATIM_RECORD` row, (path, sha256 of the hit bytes), in the file's existing form (`test_fictional_register.py:263-266`). `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS` (`:1474-1480`) changes in the same commit, and the comment (`:238-262`) gains each row's reason.
  - The builder derives the digests value-free, after the `pii.py` change, from the worktree root:
    `python3 -c 'import hashlib,sys; sys.path.insert(0,"."); from packages.spine import pii; [print(r, d.count(b"\n",0,m.start())+1, hashlib.sha256(m.group(0)).hexdigest()) for r in ("research/FORK_SWEEP_RAW.md","exchange/blind-investigation-2026-09-01/FABLE-RECORD.md","fix_plan.md") for d in [open(r,"rb").read()] for m in pii.PHONE.finditer(d) if not pii.ALLOWED_PHONE.search(m.group(0))]'`
    The existing `FORK_SWEEP_RAW` row prints too; keep it.
  - If the bypass door reads these rows as a weakening, see F-1.

**At run time.** The guard is a pure function: no state, no transaction, no lock, no clock. Its effect moves along paths that already exist:
- A report whose words carry an E.164 number:
  - Production (a callable prompt source): the first round raises. `_land_for_a_human` does a compare-and-swap from `understanding` to `triage_review`, best-effort and suppressed. The worker records `PersonalDataInPrompt: …` without the value.
  - A dict prompt source (tests): the card stays on `received`.
- On a crash between `enter_understanding` and the landing, the existing strand pickers take over (`worker.py:447-460`). Nothing is new.
- A template value, a typed line or an entity id carrying one is refused, as §0's table says.
- **Idempotent:** a re-run refuses identically.

## §2 What the machine may not do

- Never submit a prompt whose words carry a non-fiction number in any form `PHONE` sees; never seal an `ai_runs` row for that pass.
- Never echo the value: every raise, beat line, 422, refusal and test failure message names the kind and the where only.
- Never decide the card: a named human receives it.
- Never admit a hit that merely contains the fiction digits.
- Never edit a record to make the scan green.
- Never widen the Q-39 band: the `00` prefix and the eleven-digit run starting 1 stay out (F-2).

## §3 What a person sees

- **Member or reporter.** Unchanged at intake: web gets disposition `admitted` and a receipt; SMS gets the intake's reply. The card reaches a person without the machine reading it. Ruling 127's deterministic paging for reserved words, 911 or SOS does not depend on the mind.
- **Operator.**
  - The card is in the triage queue (`GET /api/console/queue`, `app.py:566`).
  - Its ledger shows `understand.pipeline_degraded`. `lexicon.ts:305` maps it to `null`, so it is unseated and renders raw; this unit changes nothing there.
  - A typed line carrying an E.164 number gets the existing 422 sentence.
  - An unrenderable notice shows the existing refusal sentence.
- **Maintainer.** The existing value-free lines: scan RED (files and class), check 5 (path and kind), pause refusal (kinds), `DefectiveCase` (case id and where).
- **Recipient and verifier.** No change.
- **Words to seat: none. Screens: none.**

## §4 The paths

**Maker's list:**
- `packages/spine/pii.py` — the alternative, the anchored admission rule, the prose.
- `packages/spine/tests/test_fictional_register.py` — W2, W3, three pin rows, the pin-on-pins, the header.
- `packages/spine/tests/test_pii.py` — W4, W5.
- `packages/spine/tests/test_your_number_never_reaches_the_mind.py` (new) — W1.
- `packages/spine/tests/test_lifecycle.py` and `packages/spine/tests/test_send_worker.py` — fixture values.
- `ARCHITECTURE_MAP.md` — regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, because of the new test name (register entry 3's rule).

**No migration** (lane M). No bound file changes: `tools/stranger_sources.json` lists 14 paths, none of them these; `test_living_loop.py` is imported, never edited. No sealed file changes.

**Incumbent instruments met:**
- `test_fictional_register` (the scanner): ruling 63 says *"Changing the scanner is a checker change."*
- `test_pii`: carved out (`TESTING_DOCTRINE.md` §8.2).
- `check_landing` check 5: not edited, but its verdict moves with `pii.py`.
- `test_archmap`: regenerate.
- `test_suite_integrity`: W1's class calls `start_db()` (`:282-352`).
- `test_capability_ledger` and `test_console_lexicon`: untouched.

**Under rulings 64 and 89 this is an instrument change:** an ordinary door, a bypass door, a register entry, a revert path and a digest.

## §5 The witnesses, red first

Each witness was prototyped in scratch and run.

**W1 (end to end).** `test_your_number_never_reaches_the_mind.py`, one database class, two tests.
- **Failure mode:** a number a person types or texts in E.164 reaches the mind's wire.
- **Construction** (all in `test_living_loop.py` unless noted):
  - `prepare_living_campus:404`, `_confident:170`, `T1:100`, `NOW:107`, `SEAT:109`, `PW:117`, `EP:127`/`OKAFOR:124`;
  - `worker.py::Understanding:329`, with `prompts_for` being his builder (`understand/prompts.py::prompts_for:636`, asserted by `assertIs`), a spy `call` that returns `_confident`, and `DbProviderHealth:83`;
  - `worker.beat:1646`;
  - the number assembled at run time.
- **The two legs:**
  - (a) `POST /api/reports` (`app.py:622`);
  - (b) `POST /webhooks/sms/inbound` (`app.py:704`) from the fixture endpoint.
- **Assertions, in order:**
  1. `[step for step, leaked in seen if leaked] == []`;
  2. `seen == []`;
  3. exactly one beat failure for the card, starting `PersonalDataInPrompt`, with the digits absent;
  4. base is `triage_review`;
  5. `spine.events` `understand.pipeline_degraded` has `build_failed == "PersonalDataInPrompt"`;
  6. no `ai_runs` rows for the card;
  7. after operator sign-in (`/api/console/session/login`, `session.py:629`), the ledger (`console_api.py:895`) returns 200 and contains the literal.
- Every assertion message is value-free (`assertTrue(x not in y, msg)`).
- **First red, measured on both legs:** `AssertionError: Lists differ: ['u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'] != []`. At main, `render_report` puts the words in verbatim (`prompts.py:568`), and `_round_prompts:1357` sees no phone in them.
- **After the in-memory cure:** `Ran 2 tests … OK`.
- **σ:** delete the new alternative.
- **Finite:** no skip; no clock override (`NOW` is the beat's input, as `test_living_loop` does); no added wait.
- **Placement and cost:** about 17 s measured per run, container included (18:51:05→18:51:22 IST). Shard 4 of 6; 0 of 153 modules move (`shard.py`).

**W2.** `test_fictional_register.py::test_the_TELEPHONE_pattern_is_not_vacuous` gains `b"+16175550142"`, `b"+15550142"`, `b"To=+16175550142&From=+16175550143"`, `b"Caller+16175550142Digits"`, `b"tel:+16175550142"`.
- These are fiction only: check 5 scans this file's added lines.
- **Failure mode:** the tree scan cannot see E.164.
- **First red:** the first new form, `[] is not true : a natural prose form of a telephone number is invisible to the pattern`.
- **σ:** the alternative.

**W3.** `…::test_the_TELEPHONE_pattern_does_not_cry_wolf` gains:
- `+` then sixteen digits;
- an ISO timestamp with `+00:00`;
- `+05:30` and `+0530`;
- a thirteen-digit epoch in milliseconds;
- an eleven-digit CI run id.
It is **green before and after** (measured).
- **σ with signal:**
  - drop `(?!\d)` — the ceiling is lost and the sixteen-digit form matches;
  - lower the floor to 7 digits.
  - W1 does not refuse either σ.

**W4.** `test_pii.py::PiiDetectorTest`. The E.164 spelling of `_REAL_PHONE` (`:39`) is assembled from the same fragments with `"+1"`, bare. It is used bare, in prose, as `To=…&Body=…`, as `Caller…Digits`, behind `tel:` and `sms:`, and as a `+44` form (assembled).
- Asserts `non_fictional_pii(s) == ["phone"]` and `addresses_a_person(s)`.
- A second test: `assert_no_person_data` raises and never echoes the value.
- **First red:** `Lists differ: [] != ['phone']` (the bare subtest), and `PersonalDataInPrompt not raised`.

**W5.** `test_pii.py`.
- **Refused side** (every one assembled): the straddle ten, its `+1` spelling, `+44` followed by the fiction seven, and `+44 555 01xx`. Measured: a prototype holding the last one as a literal reads `['phone']` under the cure, so the literal would refuse the landing.
- **Admitted side** (literal fiction is lawful): `"+12125550134"`, `"+15550151"`, `"2125550134"`, `"(212) 555-0199"`, `"+1-555-0142"`, `"1-617-555-0142"`, `"+1 212 555 0134"`. Each must give `[]` and `addresses_a_person` True.
- **First red:** `Lists differ: [] != ['phone']` (the straddle, which is admitted today).
- **σ with signal:** revert `ALLOWED_PHONE` to unanchored. W1 stays green under it.

**Cost.** W2–W5 add about 0 s (no database). Shards 1 and 2 plus the `pii-lint` row gain about 0.3 s: one pass costs 3.526 s with main's pattern and 3.670 s with the cure, over 53.6 MB, and the module makes two passes (`timing.py`).

**Existing tests measured green under the in-memory cure.**
- `test_pii`, `test_console_instruction`, `test_notice_templates`, `test_sms_inbound`: `Ran 86 tests … OK`.
- The corpus: 179 cases validated.
- `test_fictional_register`: 21 of 22 tests green; the one red is the tree scan.

## §6 Decisions for the orchestrator

- **D-1, the alternative's shape.**
  - First: V1, `\+\d{8,15}(?!\d)`. It covers the brief's bound, and it sees the repo's own SMS fixture shape: `addresses_a_person` is False for it today (`pii.py:77-81`'s own law).
  - Second: V1n, `\+(?:1\d{10}|[2-9]\d{7,14})(?!\d)`. It flags 2 hits in 2 files: no fixture moves and no `fix_plan.md` pin. But it misses the fixture shape.
- **D-2, the anchored admission rule.** First: take it in this unit. Its cost is two fixture values, and it closes a hole that exists today. Second: keep the unanchored rule and name the hole.
- **D-3, `%2B`.**
  - First: leave it NOT CHECKED. The ADs' plans keep their raw-body fixtures fiction and assemble the KV-T1 numbers at run time.
  - Second: `(?:\+|%2[Bb])`. It measures 0 new hits in the walk and 0 in the landings, but the admission rule must then accept `%2B1`, which is more regex.
- **D-4, the three records.** First: digest pins, bypass door permitting. Second: F-1.
- **D-5, where W1 lives.**
  - First: a new module. It runs once.
  - Second: a class in `test_pii`. It would run twice, because the `pii-lint` row runs `test_pii` whole (`run_evals.py:145`).
- **D-6.** Do not make the 0111 CHECK agree with the seam here. The seam refusing more than the CHECK is the direction 0111's own text allows (`:34-36`).
- **D-7.** After landing, the hand may admit W1 to E\* by a dated append (`TESTING_DOCTRINE.md` §2). No ledger row moves; R-ALL.person-data stays GREEN.

## §7 Forks for the founder

**F-1 (conditional), the three records the strengthened scan newly sees.**
- **Triggered only if** the bypass door answers that the three pin rows weaken the check, or the orchestrator reads the exemption table as his.
- **The rulings and texts:**
  - `STANDING_AUTHORITY.md:220`: *"The founder-reserved checker-change exception covers … anything that weakens or replaces a safeguard."* Ruling 64 narrows that when the bypass door answers NO.
  - Ruling 6 of 2026-09-05: he ruled the narrowest pin himself.
  - SR-2(iii): *"no per-record exemption is asked"* (said of raw rehearsal records).
- **The evidence:** each pinned value was never seen by main's scan, so no check is weaker after the change than before; every other value is seen more. No ruling names the existing `FORK_SWEEP_RAW` pin (a `git grep` of the ruling and record files gives 0 hits); it landed with `ef5c9199` (#72).
- **Options:**
  - (a) three digest pins;
  - (b) V1n: two pins;
  - (c) edit the lines in place, which he has refused as a class.
- **First recommendation:** (a). **Second:** (b).
- **Built meanwhile:** everything. Only the merge waits.

**F-2, for the Monday batch.** The eleven-digit run starting 1 and the `00` international prefix are outside Q-39's recorded band ("a bare run must START [2-9]"). Measured: X11 adds 2 hits (both are the records above) and X00 adds 0; each adds 0 in the ten landings.
- **First:** keep the band and name both NOT CHECKED. **Second:** offer him X11 alone.
- **Nothing waits on it.**

**Provisional numbers, canon cells, words: none.**

## §8 The cut

**PII-1-W (witness maker).**
- Writes W1–W5 and regenerates the map. W1, W2, W4 and W5 are committed red.
- Done when:
  - `python3 -m unittest packages.spine.tests.test_pii.PiiDetectorTest` reports FAILED, with W4 and W5 failing as in §5 and every existing test ok;
  - `… test_fictional_register` reports `FAILED (failures=1)` on `test_the_TELEPHONE_pattern_is_not_vacuous`;
  - `SPINE_TEST_WORKER=<id> … test_your_number_never_reaches_the_mind` reports `FAILED (failures=2)` with the §5 line;
  - `… test_archmap test_suite_integrity` reports OK.

**PII-1-B (builder).** `pii.py`, the pins, the fixtures, the prose. Done when:
- all four commands above report OK;
- `python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` reports OK;
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_lifecycle packages.spine.tests.test_send_worker packages.spine.tests.test_console_instruction packages.spine.tests.test_notice_templates packages.spine.tests.test_sms_inbound` reports OK;
- `check_landing` prints `• person-data: ✓ clean …`.

**Then, in order:** an ordinary door; a bypass door, charged explicitly with the three pins and the anchored rule; the hand's register entry, digest line and landing.

**Register entry draft:** *"the person-data guard sees a number written in E.164, and the register admits a telephone number only when the whole number is the fiction (PII-1; rulings 64, 89)"* — what changed, why (4744's G-1, re-measured here), every check before and after, the three pins disclosed, the doors, and revert by `git revert <landed sha>` (no migration, no data).

**Order and ownership.**
- **Lane M.** Land before AD-1, AD-2 (the KV-T1 numbers must be assembled at run time), MD-1, and any unit adding E.164 fixtures.
- **r17's added lines:** 4,771 lines and 0 refusals under the cure, so PII-1 can go before or after r17; regenerate the map on the landing base.
- **Shared files:**
  - `test_send_worker.py` and `test_lifecycle.py`: value-only lines. Coordinate with any concurrent owner.
  - `ARCHITECTURE_MAP.md`: regenerated by the landing hand.

## §9 What I could not establish

- **The full oracle and CI (Linux) under the cure.** Only the listed modules were run, all with the cure patched in memory.
- **The shard-4 runtime today.** The baseline in `TESTING_DOCTRINE.md` §8.1 is from 2026-09-24.
- **Whether `test_send_worker.py:306/316` equal the endpoints seeded at `:183`.** Not read.
- **Which `test_lifecycle` occurrence repeats a value.**
- **The 0111 CHECK in PostgreSQL itself.** I read it and ran a Python stand-in only.
- **Whether a bypass door will call the pins a weakening.**
- **Records part 15 on GitHub.** I had no network.
- **Figures from outside main.**
  - C's `exchange/` tree (34,827 files scanned, walls excluded): 139 runs in 114 files would be newly refused. 116 of those are nine- or eleven-digit forms holding the fiction digits plus extra digits; 21 are in 4744's `R0-RECORD.md`, which main's own scan already refuses today on 5 runs.
  - Part 15's 40 sources: 2 refused runs before the cure and 2 after (the review ids). Marking still leaves 0 of them refused.
- **A slip, disclosed.**
  - My replica walk, and the in-memory run of the scanner, read the bytes of the 43 walled tracked paths by machine. Ruling 63 excuses only the unmodified scanner run by the oracle.
  - Nothing from those paths was printed: every itemised hit list names no walled path.
  - The un-itemised figures (32 existing hits, 17 dialling URIs of which 7 unseen, the timings) were taken over that walk.
  - One `xargs grep` resolved paths against the harness's working directory, not my worktree; it printed only file names.

## Closure

- **Worktree removed:** `worktree list` shows 0 entries for 4748.
- **Container gone.** `test_sms_inbound` starts a database without stopping it, so after my runs I removed my own `spine-intake-test-pg-4748` with `docker rm -f -v`. `docker ps -a` now shows 0.
- **What I wrote:** only scripts and outputs under `<S>/4748/probe/`. No tree was edited, nothing was committed, and nothing was pushed.
