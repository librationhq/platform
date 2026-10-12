*Saved verbatim by the orchestrating hand from worker 5089's SubagentHandback message (DOOR-AC5-a, the ordinary door over the AC-5 model-down campaign, claude/ac5-model-down-5025 at c5df50611; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:58 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5089: the ordinary door over the AC-5 model-down campaign. Branch `claude/ac5-model-down-5025` at `c5df50611e06d1b8bb98e49401436f86166a7d56`, on top of `a2eed0dfb` (main). Report only: I built, edited, committed, pushed and fetched nothing, and ran no `gh`.

## Opening, measured
- **Clock:** `date` read `Mon Oct 12 06:19:15 IST 2026` at the start and `Mon Oct 12 06:52:00 IST 2026` at the close.
- **W at the start:** `git rev-parse HEAD` gave `c5df50611e06…`. `git status --porcelain` was empty. The branch was `claude/ac5-model-down-5025`.
- **The export:** `git archive … c5df50611 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf`, into `<scratch>/5089/x`. `find` for walled names (`sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`) returned `0`. The export holds `1760` files.
- **The host when I started:** load averages `7.83 8.56 12.46`, and one other container running (`spine-intake-test-pg-5041`).
- **I did not re-run the full campaign**, as the brief instructs (104 minutes on a shared host). Every timing below is the maker's one machine, read from the committed bytes.
- **What I read whole:** the maker's report; `FLOOR-ENUMERATIONS.md` §AC-5 (I quote only its bars); `MERGED_FLOORS_PROPOSAL.md:57` (the merged AC-5 row) and `:99–113` (ruling 96's law 4); `evals/ac5_campaign.py`; `test_ac5_model_down.py`; `evidence/ac5/README.md`; and the record.
- **The bars, as quoted:**
  - Founder lane, via FLOOR-ENUMERATIONS §AC-5: "100 healthy-to-blackhole submissions and 100 already-open-breaker submissions under the degraded network profile"; "from durable intake receipt to the raw report becoming visible and actionable in the operator queue"; "The blackhole must begin after the first group's breaker is healthy; a pre-opened breaker cannot stand in for outage onset"; "tripwire or low-confidence-language priority"; "400 kbps down / 400 kbps up / 400 ms RTT / 1% packet loss"; the five shapes "refusal, 5xx, extreme latency, open breaker, half-open re-trip", with their distribution "the hand's to propose".
  - Merged row (`MERGED_FLOORS_PROPOSAL.md:57`): "≤5.0s maximum per report (the promise is to the individual), p95 reported, zero silent loss, zero ordering inversion of tripwire/LEP priority."

## 1. The delta
`git diff --numstat a2eed0dfb..c5df50611`, verbatim:
```
2	1	ARCHITECTURE_MAP.md
1190	0	evals/ac5_campaign.py
23	0	evidence/ac5/README.md
2401	0	evidence/ac5/ac5-full-20261011T191605.json
600	0	evidence/ac5/ac5-full-20261011T191605.submissions.jsonl
7	1	packages/spine/tests/db_util.py
296	0	packages/spine/tests/test_ac5_model_down.py
```
- **The commits:** `git log --reverse` lists `12ba93369`, `8a24b0a3a`, `f3006617f`, `fb8772785`, `1ba162fed`, `c5df50611`. That is the maker's order.
- **The base:** `merge-base --is-ancestor a2eed0dfb c5df50611` → `ancestor=0`, and `rev-parse main` = `a2eed0dfb…`.
- **Scope:** nothing under `tools/`, `scripts/` or `.github/`, and no walled path.
- **File identity:** the line counts and sha256 prefixes at the tip match the maker's table on all seven files (`75ed8656…`, `1fc05cc7…`, `925cdee7…`, `8255e9b6…`, `e581b1ca…`, `b11f034c…`, `870e32f7…`).

## 2. The instrument, read whole (`evals/ac5_campaign.py`)
**What it drives:**
- **Runs and modes:** three runs (`FULL`, `:193–194`), each a fresh pinned database, a preload of 1000, a 600 s warm-up, then mode A and mode B.
- **Mode A (`:43`, `:169`):** refusal 20, 5xx 20, extreme latency 60, in episodes of `ONSET_PER_EPISODE` = 5. Each episode:
  - clears the breaker row (`_clear_breaker`, `:644–647`);
  - sends two healthy warm submissions;
  - measures the breaker with `_onset_gate` (`:649–664`): it must be closed, with a full window of 10 and 0 bad samples, or the gate raises `OnsetRuleViolation` before any timed post;
  - then fails the provider (`episode`, `:833–860`).
- **Mode B (`:170`, `:871–899`):** open breaker 80 and half-open re-trip 20. It runs as 20 windows of 4 open-breaker submissions plus one probe, sent once the DB clock reaches `open_seconds`.
- **The provider double (`FaultDouble`, `:243–278`):** it runs inside the worker at the `call` seam.
  - Refusal raises `ConnectionRefusedError` after one RTT.
  - 5xx raises `client.ProviderHTTPError("provider returned HTTP 503")`. That is the client's own class and message (`client.py:154`, `:557`).
  - Extreme latency hangs for `LATENCY_HANG_S` = 120 s with no progress.
  - The one-bar link is emulated by `link()` (`:208–213`) on the double and on the generator.
- **The generator:** a paced thread pool in the campaign process (`submit` / `_post`, `:666–705`), with `PACE_S` = 3.2 s (`:180`).
- **The worker:** `worker.run_forever(..., interval=0)` (`:335`).
- **The database pin:** `db_util.start_db(limits=True)` (`:544`).

**What it records:**
- **The raw rows:** `main` writes them, and `artifacts` carries the raw-rows sha (`:1179–1182`).
- **The environment (`:1072–1125`):** `code_sha` (`:1087`), `code_dirty` (`:1088`), `host.unpinned` (`:1109–1110`), the settings, the budgets and breaker, and `artifact_hashes`.
- **Per run:** `host_at_start/end`, pins, counts, provider calls, beat errors and harness errors (`:982–1032`).

**How it grades** (`grade_mode`, `:431–480`):
- **Latency** is `observed_at − received_at` (`:447`).
- **`received_at`** is the card's `report.received` `event_staging.created_at` (`:904–907`). Its default is `now()`, the intake transaction's start (`0002_sealed_store.sql`; `0096` header line 9). So the latency is an upper bound.
- **`observed_at`** is `clock_timestamp()` after the first `read_queue` poll that shows the card on a base in `_RATIFY_BASES` (`triage_review`, `triaged`). The route `GET /api/console/queue` makes exactly `read_queue(conn, tenant_id=tenant_id)` (`api/app.py`, the body of `console_queue`).
- **Over the floor** means `> FLOOR_S` (5.0). Lost means admitted but never actionable. Unadmitted means no receipt.
- **Inversion** (`Observation.ingest`, `:386–404`): on any poll, a tripwire or LEP card on an actionable base stands after an ordinary card created earlier.
- **The campaign verdict** is the worst complete run, ranked by RED first and then by maximum latency; any incomplete run makes the whole campaign INCOMPLETE (`:1144–1149`).

**Bar by bar, against the grader:**

| Bar | How the grader reads it |
|---|---|
| ≤5.0 s maximum per report | `slow` if > 5.0 (`:449`), per card |
| From receipt to actionable | `report.received` to the first actionable poll |
| p95 reported | `p95_s`, nearest rank (`:413–418`) |
| Zero silent loss | `lost` and `unadmitted` each make the run RED |
| Zero inversion of tripwire/LEP | `inverted`, from the observer |
| Onset from a closed breaker | `_onset_gate` raises before any timed post |
| Two modes × 100 | 100 per mode per run |
| Shapes distributed | Marked as the hand's derivation (`:39–48`); `shape_mismatch` makes the run RED |
| Law 4 | Pins checked (RED if missing, `:991`); preload ≥ cards created; warm-up; three runs |

Every bar has a clause, and each clause reads the bar's own words.

**Bars not measured as written:** all five are named in the docstring and taken up in item 6.
- the one-bar profile on the API and queue-read sockets;
- the pinned box for the API and worker (only the database is pinned);
- the shipped 30 s worker beat;
- the real wire client;
- natural breaker recovery (the breaker is cleared instead).

## 3. The record's counts, re-derived from its bytes
My script is `<scratch>/5089/recount.py`. It recomputes every latency from the two timestamps rather than trusting the stored field.
```
rows 600 sha_match True
admitted_with_receipt 600 actionable 600 lost 0 unadmitted 0
max |recomputed - stored latency_s| 0
instrument margin observed-record: max 0.348328 min 0.008873
run 0 mode A: within=50/100 max=18.048 p95=17.020 inverted=11 | record within=50 ...
run 0 mode B: within=100/100 max=4.966 p95=4.825 inverted=1
run 1 mode A: within=51/100 max=17.748 p95=17.424 inverted=5
run 1 mode B: within=98/100 max=5.139 p95=4.811 inverted=3
run 2 mode A: within=50/100 max=21.554 p95=18.122 inverted=7
run 2 mode B: within=95/100 max=5.502 p95=4.930 inverted=5
inverted total 32
extreme-latency episodes 36 (sizes [5]); later cards over 144/144; first within 31/36; first range 4.565-5.788
('refusal', '5xx') n=120 within=120 over=0 max=2.153
('open_breaker',) n=240 within=240 over=0 max=1.241
('half_open_retrip',) n=60 within=53 over=7 max=5.502
LEP card_landed 32 inverted 32
tripwire card_landed 27 inverted 0
inverted not LEP-landed []
LEP not landed 65 of which inverted 0
realized {extreme_latency: timeout 180, refusal: transport_error 60, 5xx: transport_error 60, open_breaker: breaker_open 240, half_open_retrip: timeout 60}
```
- **The over-floor lists:** each run's and mode's recorded `over_floor` list equals my recomputed one (the script asserts it).
- **The brief's figures:** every count the brief names is supported by the bytes.
- **Hashes:** `shasum -a 256` of the raw rows is `870e32f782c89082…`, equal to `artifacts`. The record itself is `b11f034cc55f6467…`, equal to the maker's printout.
- **Record identity:** `code_sha fb8772785d49…`, `code_dirty []`, `graded_run 2`, `verdict RED`. The wall is 19:16:05Z to 21:00:11Z.
- **Inversion evidence:** every mode-A inversion stood behind the first mode-A warm card of its run (r0-190, r1-184, r2-190). Every mode-B inversion stood behind a timed ordinary open-breaker card. Each lasted 16–27 polls.
- **The two commits after `fb8772785` do not change the measurement.** `git diff fb8772785..1ba162fed` changes only `_round`'s docstring and the witness's literal floats, which became arithmetic floats.
  - The record's `artifact_hashes` equal the blobs at `fb8772785`: `ac5_campaign.py 8a3bf9fe…`, `test_ac5_model_down.py a403a369…`.
  - `db_util`, `pipeline.py`, `worker.py` and `queue.py` are byte-equal between `fb8772785` and the tip.
  - `c5df50611` adds only the two evidence files.

## 4. Both causes, read in the code
**Mechanism 1 (the 5.0 s floor).**
- **One pass at a time:** `worker._understand` walks pending cards serially: `for card_id, input_refs in _pending_cards(` (`worker.py:595`), then `walked = understand_and_route(` (`:610`).
- **The card deadline:** it is armed at pass start, `card_deadline_at = time.monotonic() + BUDGETS["card_landing_seconds"]` (`pipeline.py:1673`), with `"card_landing_seconds": 4.5` (`:107`).
- **Landing, then the re-await:** at the deadline the pass lands the card and then waits again (`:1753–1757`):
  ```
  _land_the_card(conn, tenant_id, card_id,
                 BUDGETS["card_landing_seconds"])
  landed = True
  late, none_left = _await_round(at_deadline, health,
                                 round_started, leaves)
  ```
- **Where the wait ends:** `_wait_alive` sets `anchor = round_started` (`:522`) and `live = anchor + BUDGETS["first_progress_seconds"]` (`:524`), and ends `"first_progress"` with no progress. The budget is `"first_progress_seconds": 6.0,  # FOUNDER-RATIFIED 2026-08-26 (D-135)` (`:96`).
- **Then the pass stops:** the failed U1 gates the rest, `if round_ is ROUNDS[0] and _gated(claims):` → `break` (`:1854–1855`).
- **The bytes agree:** within an episode, landing-to-landing gaps run min 6.067 s, median 6.303 s, max 8.968 s, while receipts arrive at median 3.202 s (min 3.005, max 3.407). One pass of about 6.3 s per card, against arrivals every 3.2 s, makes a queue.
- **Verdict:** the cause is true of the code.

**Mechanism 2 (ordering inversion).**
- **`card_landed` does not reach the outage floor.** `card_triage_signals.degraded`, as last restated by 0113 (`0113_card_deadline_floors_the_queue.sql:42–54`), keys only on `s.literal = 'understand.pipeline_degraded'`. `understand.card_landed` does not feed it.
- **The rank:** `triage_rank` (`0018:119–126`) is `CASE WHEN tier_rank = 1 THEN 1 WHEN refused THEN 1 WHEN degraded THEN tier_rank ELSE 3 END`. The queue orders `ORDER BY intake_rank, card_created_at, card_id` (`console/queue.py:116`; `0038:102`).
- **The consequence:** a landed LEP card that is not yet degraded ranks 3. It sits behind earlier ordinary cards until its pass seals at about 6 s.
- **Migration 0114's header (`:20–24`), verbatim:** "The §5.1a(iv) floor views (0018/0022/0113) key on the CONCLUSION literal and are deliberately not widened here: a landed-but-healthy card sorts by tier/arrival like any card an operator can already see; flooring it would put every slow-thinking pass above real outage victims."
- **Confirmed:** this is a recorded design colliding with a ratified clause, so it is a fork for the founder and not a maker's cure. It matches item 49 (`FOUNDER-BATCH-2026-10-11.md:345–347`).

## 5. The witnesses (`test_ac5_model_down.py`, 12 tests)
- **The count:** 12 tests, in three classes: `ThePinnedBoxIsAsked` 2, `TheRecordReadsAsNoPersonData` 1, `TheSmokeCampaign` 9.
- **What the product assertion covers:** only `test_zero_silent_loss` (`:265–270`), which checks that `lost == []` and `unadmitted == []`.
- **The verdict is printed, not asserted:** the smoke prints `AC-5 smoke (not asserted): …` (`:131–135`).
- **The docstring says so plainly (`:33–37`):** "WHAT THIS MODULE ASSERTS OF THE PRODUCT: zero silent loss, and nothing else. The floor's maximum and its zero-inversion clause are graded in the full campaign's record … a gate witness that reds on a product finding the founder has not ruled on would block every landing, so the smoke's own verdict is computed, printed, and not asserted." That makes it honest as a witness.
- **The sabotages I re-drove**, each in the export. In a non-git export, `test_the_record_carries_law_two` is red throughout for the reason given in item 10.

| Sabotage | Result | Restore |
|---|---|---|
| S2: `lost.append` removed | `FAIL: test_a_DROPPED_receipt_reds_the_campaign` / `AssertionError: 'r0-3' not found in []` / `Ran 12 tests in 145.971s` / `FAILED (failures=2)` | `cmp=0` |
| S3: the inversion branch made `False and …` | `FAIL: test_a_REORDERED_queue_reds_the_campaign` / `AssertionError: 'r0-10' not found in []` / `Ran 12 tests in 148.375s` / `FAILED (failures=2)` | `cmp=0` |
| S6: latency measured from `t_acked` | `FAILED (failures=22)`, `Ran 12 tests in 152.581s` | `cmp=0` |
| Rounding: `return round(x, 6)` → `return x` | `FAIL: test_a_ten_digit_fraction_is_rounded_away` (two ten-digit fraction runs listed; not reproduced here) / `FAILED (failures=1)` | `cmp=0`, then clean: `Ran 1 test in 0.000s` / `OK` |

- **The S6 run, in detail:** 20 receipt-moment subtests failed (every timed seq, e.g. `4.399457 not greater than or equal to 4.645769`), plus `test_a_LATE_card_…` (`'r0-3' not found in ['r0-4', … 'r0-7']`), plus the law-two failure. The maker saw 20 for S6 alone. The extra LATE failure depends on timing, and it bites in the right direction.
- **Final check:** the export's instrument was `cmp`-equal to the committed blob before every clean run, and again at the close.

## 6. The disclosed departures
The instrument carries seven `ponytail:` marks: `:36` (graded on the observed upper bound), `:55` (cleared breaker), `:80` (wire client not exercised), `:88` (no kernel-level profile), `:95` (shipped 30 s interval not measured), `:105` (API, worker and generator unpinned) and `:255` (random-draw order). Where each one shows outside the docstring:
- **Unpinned:** named in the record, `environment.host.unpinned ["api (uvicorn)","worker","generator","observer"]`.
- **Worker interval:** the record carries `settings.worker_interval_s 0`, a value only. The shipped 30 s figure is in the docstring and the maker's report.
- **Network emulation:** the record carries `settings.profile` and `model.serving` ("FaultDouble at the pipeline call seam … no provider, no network"). It does not say in words that the profile is applied only at the application boundary.
- **Cleared breaker:** in neither the record nor the README. The record's episodes carry only the measured `onset_gate`.
- **The README** names none of the departures itself. It points to the docstring, which "defines … every ceiling".

All five are disclosed in committed text on the branch and in the maker's report §6. None is undisclosed. See A1 for the record standing alone.

**The shared host:** the record carries it as data. All three runs show `other_containers_running: 5`. Run 2's `host_at_end.loadavg` is `[27.013672, 32.144531, 31.291992]`.

## 7. The gate cost
This is the shard runner's own code, run on the export:
```
discovered 155 ac5 in True
check_complete []
5 25 AC5 ['test_ac5_model_down', 'test_assignment', 'test_cascade', … 'test_walk_join']
```
- **Where the smoke lands:** partition index 5, which is `SPINE_SHARD_INDEX=6` (`chosen = [(k, shards[k - 1])]`). It is the one shard with no HEAVY module.
- **Every shard changes, not only one.** `test_ac5_model_down` sorts first among the non-heavy modules, so every non-heavy list moves one shard over. Comparing the partition with and without the module, each shard keeps only its heavy member ("unchanged 1"; shard 6 keeps 0). Shard 6 becomes ac5 plus the 24 non-heavy modules that sat with `test_damper` at main.
- **The smoke's local wall:** 143.295, 145.971, 148.375 and 152.581 s in my four full runs.
- **Shard 6's local wall is not established.** Only 5 of its other 24 modules have local times in the hand's reports:
  - `test_console_freeze` 16.850 s (`store/M-S4d-cures-3-5-report.md:201`)
  - `test_console_panel_sentences` 0.109 s (`floors/DOOR-TERM1-a-r2-5060.md:81`)
  - `test_journey_5_verifier_establishes` 27.598 s (`floors/DOOR-AC16-a-r2-5028.md:161`)
  - `test_overlay_release` 317.670 s (`journeys/M-J6-4956-round2-report.md:73`)
  - `test_proof_chain` 31.810 s (`floors/DOOR-CHAIN1-a-5068.md:114`)

  With ac5 that is at least about 540 s across 6 of 25 modules, from different machines. It is a floor, not a wall.
- **CI:** not measurable from here.

## 8. The evidence's hygiene
- **The README** names both files, what each carries, and what a reader may conclude: "A record is what one machine measured once; it is not a gate verdict." It says that rows carry seq ids, never card ids or contents.
- **Card ids and contents:** a UUID grep over both files gives 0 and 0. `content_text` / `"text"` / `reporter` gives 0 and 0.
- **Rounding:** no float with more than six decimals in either file (`grep -oE "[0-9]+\.[0-9]{7,}"` → 0).
- **The register:** in an indexed scratch copy (`cp -R`, `git init`, `git add -A`, 1760 files indexed, no commit), `test_fictional_register` gave `Ran 13 tests in 14.019s` / `OK`.
- **The first, uncommitted record** is in `scratchpad/5025/first-record/`:
  - sha256 `a99e847bb4df150c…`; the raw rows match its own `artifacts` (`sha_match True`); `code_sha 8a24b0a3a553`, `code_dirty []`, `verdict RED`, `graded 1`.
  - My script gives: 600/600 actionable, 0 lost; later extreme-latency cards over 144/144; first cards within 33/36; LEP card_landed 46, all 46 inverted; tripwire card_landed 24, 0 inverted; half-open 11/60 over.
  - It agrees with the committed record on both clauses.

## 9. `db_util.limits`
- **The change:** `PINNED_BOX = ("--cpus", "2", "--memory", "8g")`, and `start_db(limits: bool = False)` splices it in only when it is true.
- **The callers** (`grep -rn "start_db(" --include='*.py'`, excluding the definition and bare calls): only `evals/ac5_campaign.py:544` (`limits=True`), plus the witness's mocked `db_util.start_db(**kw)` (`test_ac5_model_down.py:81`). There are 177 bare `start_db()` calls.
- **Other references:** the non-call references (`test_worker_seams.py:817` patch, the `test_suite_integrity` AST scan, comments) pass no `limits`.
- **Effect:** no other witness's outcome moves. `test_the_default_start_carries_no_pin` passed in all my smoke runs.

## 10. The modules
All on the export, one per call, `SPINE_TEST_WORKER=5089`.

| Run | Verbatim result |
|---|---|
| test_ac5_model_down | `Ran 12 tests in 143.295s` / `FAILED (failures=1)` (`test_the_record_carries_law_two`: `Regex didn't match: '^[0-9a-f]{40}$' not found in ''`) |
| test_pipeline | `Ran 82 tests in 80.444s` / `OK` |
| test_console | `Ran 54 tests in 25.798s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 25.418s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 42.147s` / `OK` |
| tools/archmap.py --check | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit=0 |
| person-data guard | 4519 added lines (2+1190+23+2401+600+7+296), `hits []`; whole-file scans of the record and the raw rows `[] []` |

**Why `test_ac5_model_down` is not green in my export:** its one red is caused by the export having no `.git`. `environment()` reads `code_sha` from `git -C REPO rev-parse HEAD` (`:1087`), which is empty outside a checkout.
- **In W the input is valid:** `git -C W rev-parse HEAD` returns the 40-hex `c5df50611e06…`.
- **The record satisfies the test's later assertions:** they never ran, because the test stops at its first assertion. I checked them against the committed full record instead, and every one holds (env fields `[True]*6`, run keys `True`, histogram totals `True` in all three runs).
- **What stays a claim:** a green run of the module in a git checkout is the maker's (`Ran 12 tests in 153.479s` / `OK`). I did not make a commit to reproduce it.
- **Commit messages:** the guard flags `email` in all six commit messages. That is the `@anthropic.com` attribution trailer only. It flags `phone` in `f3006617f`, the load-average float the maker disclosed.

## 11. Close
- **W:** `git rev-parse HEAD` gives `c5df50611e06…`, and `git status --porcelain | wc -l` gives `0`. Unchanged.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5089` gives `0`.
- **Deleted:** the export, the indexed copy, the tar, the backup and the logs. `recount.py` and `sab.py` remain in `<scratch>/5089/`.
- **H's porcelain:** the hand's five entries, unchanged (` M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`).

## BLOCKING
**None.**

## Advisory
- **A1. The record does not stand alone on its departures.**
  - The cleared breaker per mode-A episode, and the fact that the one-bar profile is applied only at the application boundary (not on the API or queue-read sockets), appear in neither the record nor the README. They are only in the instrument's docstring (`:54–57`, `:83–90`), which the README designates.
  - A reader of the JSON alone would miss them.
  - Cure for the hand to dispatch: a `departures` field in `environment`, or one README paragraph naming the five, with the shared-host load called out in words.
- **A2. The instrument cites a file that is not in the tree.**
  - `evals/ac5_campaign.py:18` attributes the measurement sentence to "the founder lane's words, `exchange/FLOOR-ENUMERATIONS.md` §AC-5".
  - That file is the hand's, untracked in H, absent at the tip and at main (`ls-tree` printed nothing). The onset-rule quote (`:61–62`) has the same source.
  - Its landing should follow or accompany FLOOR-ENUMERATIONS being kept by the founder (ruling 257's "the hand's until the founder keeps or strikes it"). If he strikes it, the lane words in a committed docstring lose their basis.
- **A3. A sentence in quotation marks with no source.**
  - `:120–121`: "a tripwire or low-confidence-language report never lands behind an ordinary one submitted earlier".
  - It is found nowhere else in the public tree, and it is not in FLOOR-ENUMERATIONS. It reads as a quotation but has no attribution.
  - Either attribute it or drop the quotation marks and call it the instrument's reading (errors ledger §8, "quotation marks around canon I had compressed").
- **A4. The inversion definition counts only ordinary cards submitted earlier.**
  - An ordinary card submitted later but ranked ahead of a priority card would not count. That is reachable through `triage_rank`'s `WHEN refused THEN 1` floor.
  - It is unreachable in this campaign, because no shape seals a model `refusal` cause: the "refusal" shape is a transport refusal, realized as `transport_error` 60/60 per the record. So the measured counts are unaffected.
  - Name the narrowing in the docstring.
- **A5. Mechanism 1's RED depends on the arrival rate.**
  - It holds because arrivals (3.2 s, at the damper's admission ceiling, `settings.pace_s` in the record) are faster than one extreme-latency pass (about 6.3 s).
  - The pace is disclosed, but the maker's cause sentence does not say that dependence. The founder and the AC5-FLOOR-1 cure unit should have it in one line.
  - Any cure that shortens `first_progress_seconds` touches a founder-ratified figure (`pipeline.py:96`, D-135) and `card_landing_seconds` (D-137). The cure brief should fence both.
- **A6. Adding the smoke reshuffles every statespec shard.**
  - It does not just add about 150 s to one shard: every non-heavy module moves one shard over (item 7). Each shard's wall and the critical path change.
  - The maker's "adds about 143–153 s to one statespec shard" is true of the module's own time, but it understates the change.
- **A7. Two witness notes.**
  - `test_the_record_carries_law_two` needs a git checkout with a HEAD (red in a non-git export). This is the same class of dependency as `test_fictional_register`'s index; it is harmless in the gate's clone and CI checkout. Worth one docstring line.
  - When AC5-FLOOR-1 cures mechanism 1, the smoke's stated reason for not asserting the maximum ("a product finding the founder has not ruled on") will no longer fit that clause. The smoke should then begin asserting it.
- **A8. Witnesses written after the code, disclosed.**
  - The maker discloses that the onset, loss, inversion, floor and receipt-moment witnesses were written after the engine's first draft, and that their red was shown by sabotage. That departs from ruling 99's red-first order.
  - My re-drives confirm S2, S3, S6 and the rounding witness bite. Whether the order is acceptable is the hand's call.
- **A9. A phone-shaped value in a commit message.**
  - `f3006617f`'s commit message carries a phone-shaped load-average value (disclosed by the maker; the guard flags `phone`).
  - If the branch lands by merge rather than squash, that message enters main's history permanently. That is the hand's landing call.
- **A10. A wording slip in the maker's report.**
  - "The first card of each episode stayed within the floor in 31 of 36 episodes (4.565–5.788 s)": the range is over all 36 first cards, five of which are over the floor (5.033–5.788 s). It is not the range of the 31.
  - The counts are right.

## Could not verify
- **The full campaign was not re-run (by instruction).** Every latency is the maker's one machine, on a shared host at load up to 27–32 with the API and worker unpinned.
  - I establish that the bytes are self-consistent and that both mechanisms are structural in the code: the serial worker plus the 6.0 s budget, and the view keyed on the conclusion literal.
  - Whether the marginal overruns (first cards 5/36, probes 7/60) are load-driven is not established, as the maker says.
- **The inversion detector's live output in the full campaign** cannot be re-derived from the raw rows, which carry no queue snapshots. I verified that its output is consistent with the rows (32 inverted = exactly the 32 LEP card_landed rows; none on any other path) and that the detector bites (S3).
- **A green run of `test_ac5_model_down` in a git checkout** is the maker's claim. Mine is 11/12, with the one red attributable to the export lacking `.git` (item 10).
- **CI** is out of reach without `gh`: whether `ubuntu-latest` accepts `--cpus 2 --memory 8g` for the smoke's container, the smoke under CI's Python 3.12, and every CI shard's wall.
- **Shard 6's local wall:** 19 of its 25 modules have no local time I could find.
- **The walled lanes:** the sealed lane's meaning of the five shapes (whether "refusal" is a transport or a model refusal) and the source of the quoted sentence at `:120–121`. Both lanes are walled, and I opened neither.

SAFE
