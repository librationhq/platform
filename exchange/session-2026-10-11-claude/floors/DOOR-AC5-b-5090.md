*Saved verbatim by the orchestrating hand from worker 5090's SubagentHandback message (DOOR-AC5-b, the ruling-64(b) door over the AC-5 model-down campaign, claude/ac5-model-down-5025 at c5df50611; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:55 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5090 (bypass vantage, ruling 64(b)) on AC-5 model-down, branch `claude/ac5-model-down-5025` at `c5df50611e06d1b8bb98e49401436f86166a7d56`. I only reported; I wrote nothing in any worktree.

**Verdict: REFUSED.** No existing checker is weakened, skipped or bypassed. The block is a behaviour finding (B1): `db_util.py` is a file the stranger source contract pins by sha256, the unit changes it without re-binding, so an existing gate test goes red at the tip. That also means the brief's premise "ruling 123 not engaged" is false.

## Opening, measured
- **Clock:** `date` read `Mon Oct 12 06:23:14 IST 2026`, before the 06:30 the brief assumed.
- **W:** HEAD `c5df50611e06d1b8bb98e49401436f86166a7d56`, porcelain empty.
- **Commits:** `a2eed0dfb..c5df50611` holds six: 12ba93369, 8a24b0a3a, f3006617f, fb8772785, 1ba162fed, c5df50611.
- **Export:** made with `git archive` excluding the three walled paths. 2,108 tar entries; 0 match `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, DOSSIER, `crucible/ANSWERS`, `.env`.
- **Indexed copy:** 1,760 files, which is the tip's 1,803 minus 43 under the walled paths. I counted those by filter and never listed or opened them.
- **H:** porcelain is the hand's five entries, unchanged.
- **Full campaign:** not re-run (104 min), per the brief.

### 1. The delta
- `git diff --name-status a2eed0dfb..c5df50611 -- packages/spine/tests evals tools scripts .github db exchange` → `A evals/ac5_campaign.py`, `M packages/spine/tests/db_util.py`, `A packages/spine/tests/test_ac5_model_down.py`. Nothing under `tools/`, `scripts/`, `.github/` or `db/`, and no register entry.
- The whole delta by `--numstat` is those three plus `ARCHITECTURE_MAP.md` (+2 −1) and the three `evidence/ac5/` files.
- `git diff --stat … -- tools/stranger_sources.json evals/run_evals.py evals/statespec_shards.py` printed nothing, exit 0. The oracle's rows (`GATES`, `GATE_CHECKS`, run_evals.py:40-147) are untouched.
- **The campaign is swept by no oracle row:**
  - The only test runner, `statespec_shards.py`, globs `TESTS.glob("test*.py")` under `packages/spine/tests` (:115-116, :140, :262).
  - No GATES or GATE_CHECKS row names it.
  - CI runs only `python evals/run_evals.py` (ai-code-gates.yml:108).
  - `grep -rln ac5_campaign` finds only the campaign itself, the new test (which loads it by path), the evidence README and the record.
  - So the campaign's code runs in the gate only through the smoke.
- **`tools/stranger_sources.json` is unchanged, but ruling 123 IS engaged.**
  - Line 13 of that file binds `"packages/spine/tests/db_util.py": "1fdd84c38d3f…"`.
  - `git show a2eed0dfb:packages/spine/tests/db_util.py | shasum -a 256` → `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673`. The tip's copy → `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8`.
  - See B1.

### 2. `db_util.py` (+7 −1), the diff whole
```
-def start_db() -> None:
+#: Ruling 96's pinned small box (AC-5, AC-12, AC-15 for Phase 1). Asked for
+#: by `start_db(limits=True)` only; every other start is unpinned, as before.
+PINNED_BOX = ("--cpus", "2", "--memory", "8g")
+
+
+def start_db(limits: bool = False) -> None:
@@
     r = _run("docker", "run", "-d", "--name", CONTAINER,
+             *(PINNED_BOX if limits else ()),
              "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE,
```
- **Default path:** with `limits=False`, `*()` splices nothing, so the `docker run` arguments are main's, argument for argument. The pin witness `test_the_default_start_carries_no_pin` passed in my clean run (the first three dots: two pin tests and the rounding test).
- **Callers:** `grep -rn 'start_db('` over packages, evals, tools, db and scripts finds 188 lines. 183 are the no-argument spelling. The other five are the definition, a comment (db_util:53), a docstring (ac5_campaign:104), the campaign's `db_util.start_db(limits=True)` (ac5_campaign:544), and the pin witness's `start_db(**kw)` under a mocked `_run` (test_ac5_model_down:81). No aliased import exists. test_worker_seams:817 replaces `start_db` with a mock.
- **The maker's question (§6) — I refuse the confirmation.**
  - On the preamble alone I would have confirmed. Its deciding sentence is "Every change to a checker, gate, guard, workflow or `tools/` instrument that lands by the hand is entered here before it merges" (CHECKER_CHANGES.md:3). `db_util` asserts nothing and is none of those. The register's own notes (:306, :308) leave behaviour witnesses on their own `db_util` fixture unentered.
  - But `db_util.py` is a bound file. Ruling 123 (RULINGS_2026-09-30.md:15-19) says "A re-binding is an instrument change … Applies tonight and to every later bound file", and the hand's reading there says "it covers every later lawful change to a bound file".
  - So an entry is owed, through ruling 123, if the cure keeps the change in `db_util`.
- **What that entry's "what changed" must say:**
  - (i) `db_util.py` +7 −1: `PINNED_BOX` and `start_db(limits: bool = False)`, spliced into `docker run` only when asked, the default arguments unchanged (witness `test_the_default_start_carries_no_pin`).
  - (ii) `tools/stranger_sources.json` `files["packages/spine/tests/db_util.py"]` moves from `1fdd84c3…` to the landed digest (`925cdee7…` at this tip).
  - Plus: the refusal recorded first (check_source's refusal at the unbound tip); the ordinary door and a second door charged "does this bind unreviewed bytes or weaken the instrument?"; the revert path (the db_util change and the re-binding together, newest first — reverting only the digest leaves the contract refusing); his digest.
  - The hand has the maker write it (ruling 235) before any door re-reads.

### 3. The new module's witnesses, by AST
12 `def test_`. No decorator other than `classmethod` on setUpClass and tearDownClass. The tokens `skip`, `expectedFailure` and `SkipTest` are absent from the module and from the campaign.

| test | assertions |
|---|---|
| `ThePinnedBoxIsAsked.test_the_default_start_carries_no_pin` (pin) | assertNotIn ×2 |
| `ThePinnedBoxIsAsked.test_limits_pass_two_cpus_and_eight_gib` (pin) | assertEqual, assertLess |
| `TheRecordReadsAsNoPersonData.test_a_ten_digit_fraction_is_rounded_away` (rounding) | assertEqual, assertIn |
| `TheSmokeCampaign.test_the_database_box_is_pinned` (live pin) | assertEqual ×2 |
| `test_a_PREOPENED_breaker_fails_the_onset_rule` (S1) | assertRaises, assertEqual ×2 |
| `test_a_DROPPED_receipt_reds_the_campaign` (S2) | assertIn, assertEqual |
| `test_a_REORDERED_queue_reds_the_campaign` (S3) | assertTrue ×2, assertIn, assertEqual |
| `test_a_LATE_card_reds_the_campaign_whatever_the_p95` (S4) | assertTrue, assertIn, assertGreater, assertEqual |
| `test_every_timed_submission_is_measured_from_its_sealed_receipt` (S6) | assertEqual ×3, assertIsNotNone, assertGreaterEqual ×2, assertLess |
| `test_the_smoke_record_renders_without_a_phone_shape` | assertEqual ×2 |
| `test_zero_silent_loss` | assertEqual ×2 |
| `test_the_record_carries_law_two` | assertRegex, assertTrue ×4, assertEqual ×3, assertIn ×2 |

- **The smoke asserts** zero silent loss: `grade[mode]["lost"] == []` and `["unadmitted"] == []`.
- **It only computes and prints** the 5.0 s floor and the inversion clause: the `print(... "(not asserted)" ...)` in setUpClass (:130-135).
- **Docstring (:33-37):** "WHAT THIS MODULE ASSERTS OF THE PRODUCT: zero silent loss, and nothing else … a gate witness that reds on a product finding the founder has not ruled on would block every landing, so the smoke's own verdict is computed, printed, and not asserted." The campaign's docstring opens "A MEASUREMENT, NOT A GATE ROW." That states plainly that no gate asserts the floor until he rules. It does not claim more than the asserts do; it claims slightly less (A2).
- **Does printing a RED without asserting it bypass an existing checker?** No, judged by their rules:
  - `test_suite_integrity` refuses uncollected, duplicated, unreachable or async tests, skip and expected-failure markers, DB-reading classes without `start_db`, and test subpackages. It says of itself "it proves every defined method is COLLECTED and RUNNABLE, never that any of them asserts anything real". The printed clauses are not tests, and every test here asserts.
  - `test_capability_ledger` governs ledger rows. The AC-5 row is untouched: `AMBER`, floor `UNMEASURED`, witness `tests/test_pipeline.py::DegradedLandingTest::test_AC5_…` (CAPABILITY_LEDGER.md:141). No row claims the floor, so no rule (a GREEN needs a measured floor with `record=evidence/floors/…`, :219-220, :572-588, :669-676) is engaged. test_pipeline is not in the delta.

### 4. Sabotages re-driven, restored with `cmp`
| sabotage | result | restored |
|---|---|---|
| pin on every start (`*PINNED_BOX,`) | `FAIL: test_the_default_start_carries_no_pin` · `AssertionError: '--cpus' unexpectedly found in ('docker', 'run', … '--cpus', '2', '--memory', '8g', …)` · `Ran 2 tests in 0.001s` · `FAILED (failures=1)` | `cmp=0` |
| S2, loss not counted (`lost.append` → `pass`) | `FAIL: test_a_DROPPED_receipt_reds_the_campaign` · `AssertionError: 'r0-3' not found in []` · `Ran 12 tests in 150.824s` · `FAILED (failures=2)` | `cmp=0` |
| S4, per-card floor removed (`if False:`) | smoke printed `GREEN · mode_a max 17.212s`; `FAIL: test_a_LATE_card_reds_the_campaign_whatever_the_p95` · `AssertionError: 'r0-3' not found in []` · `Ran 12 tests in 156.574s` · `FAILED (failures=2)` | `cmp=0` |

The second failure in the S2 and S4 runs is the environmental law-two failure explained in §8. `test_zero_silent_loss` stays green under S2, as expected: the detector carries that bite.

### 5. The evidence as a claim
- `git diff fb8772785..c5df50611` on the two sources:
  - The campaign changes only its `_round` docstring.
  - The witness changes its class docstring and one literal line: `[4.3623046875, 28.8173828125]` → `[4 + 1484 / 4096, 28 + 3348 / 4096]`. Python confirms `True True 4.362305`.
  - No measuring line changed.
- **The record:** `code_sha fb8772785d49a35386bda4b16cc2b5b41e89f110`, `code_dirty []`. All six `artifact_hashes` equal `git show fb8772785:<file> | shasum -a 256` (campaign `8a3bf9fe…`, witness `a403a369…`, db_util `925cdee7…`, pipeline `cd2045df…`, worker `8402f79f…`, queue `47af3756…`). No product file changes in the delta.
- **Hashes:** `.submissions.jsonl` → `870e32f782c89082b89621488d2b2a5fa314f6a170a75c638761c3680fbfd0a9`, which equals `artifacts`. The record hashes to `b11f034c…6fc6d`.
- **README sentences:**
  - True: the file naming, the field lists, "one row per timed submission" (600 = 3 × 200), and "sequence ids, never card ids" (0 UUID-shaped strings in either file).
  - One imprecision, A4.

### 6. The person-data register
- `test_fictional_register` on the indexed copy: `Ran 13 tests in 12.496s` / `OK`.
- `pii.non_fictional_pii` over every added line of the delta: 4,519 lines (2 map, 1,190 campaign, 23 README, 2,401 record, 600 jsonl, 7 db_util, 296 witness). `lines with kinds: 0`; the concatenation gives `[]`.
- **Rounding changed no measured value:**
  - Recomputing every row's latency from its unrounded ISO timestamps gives max |difference| `0`.
  - 0 latencies lie within 1e-6 of 5.0.
  - Over-floor counts are 156 both ways (50, 0, 49, 2, 50, 5 by run and mode).
  - Every run and mode maximum in the rows equals the record (for example, run 2 mode A 21.55439 both).
  - Latencies are microsecond differences, so rounding to six places loses nothing.

### 7. The shard
- Using `statespec_shards`'s own functions at the tip: `discover` returns 155 modules; `partition(mods, 6)` puts the new module in **shard 6** (25 modules, no HEAVY module); `check_complete` returns `[]`. All 155 are assigned once.
- Because the new module sorts first among the non-heavy modules, 149 pre-existing modules change shard. That is a reshuffle; nothing is dropped.
- **Gate cost, local figure:** 147.0, 150.8 and 156.6 s for the whole module on this machine (Python 3.14.3).

### 8. Modules, one per call
| run | result |
|---|---|
| `test_ac5_model_down` (export) | `Ran 12 tests in 147.010s` / `FAILED (failures=1)`; smoke line `RED · mode_a max 16.068s … ['4 over 5.0 s'] · mode_b max 4.611s …` |
| `test_migrations` | `Ran 10 tests in 0.604s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 42.611s` / `OK` |
| `test_fictional_register` (indexed) | `Ran 13 tests in 12.496s` / `OK` |
| `test_capability_ledger` (indexed) | `Ran 3 tests in 0.775s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |

- **The one `test_ac5_model_down` failure is the environment, not the unit.** `test_the_record_carries_law_two` failed with `Regex didn't match: '^[0-9a-f]{40}$' not found in ''`. The export has no `.git`: `git -C <export> rev-parse HEAD` → `fatal: not a git repository`, exit 128.
- The same law-two fields hold on the committed full record: 40-hex sha, 128 migrations, 7 releases, every key present, histogram total equal to measured for every run and mode.

### 9. Close
- W HEAD is still `c5df50611…` with porcelain empty.
- `docker ps -a --format '{{.Names}}' | grep -c 5090` → `0`, after every run.
- The export, the indexed copy, the tarball and the backups are deleted. Left in `<scratchpad>/5090/`: the run logs and the two helper scripts in `bin/`.
- `date` at close: `Mon Oct 12 06:51:17 IST 2026`.

## BLOCKING
**B1. The unit changes a file bound by the stranger source contract and does not re-bind it, so an existing instrument refuses the tip.**
- **The binding:** `tools/stranger_sources.json:13` pins `packages/spine/tests/db_util.py` at `1fdd84c3…`, main's blob. The tip's copy is `925cdee7…`.
- **The refusal:** `tools/stranger.py:132-149` `check_source()` lists `db_util.py` among its required files (:143), computes sha256 of each (`stranger_capture.py:181-182`), and raises `Refused('source differs from reviewed contract: ' + name)` on a mismatch.
- **The gate test:** `test_stranger.py:343-344` (`test_source_contract_matches_actual_capture_bindings`) calls `stranger.check_source()` on the real tree, with no condition. It is swept by the `spine-statespec` row, so the oracle goes red at this tip.
- **How established:** by reading these lines and the two digests. I did not run `test_stranger`, because it is not among the brief's named modules.
- **Why I block although no check is weakened, skipped or bypassed:** the instrument works and refuses. But the unit as committed cannot pass the gate, and the in-place cure is itself an instrument change that does not exist yet. Ruling 123 calls a re-binding of this contract "an instrument change under ruling 64", needing a second door charged "does this bind unreviewed bytes or weaken the instrument?" and a register entry. A SAFE from me would be read as covering a binding I never saw.
- **The maker's §6 judgment fails on this ground**, and the brief's "ruling 123 not engaged" is false.
- **Cure options (for the orchestrator to dispatch):**
  - (a) Re-bind under ruling 123 with the entry described in §2.
  - (b) Leave `db_util.py` byte-identical to main and apply the pin from the campaign, for example its own start, or `docker update` after `start_db()`. No bound file changes and no entry is owed. That option is not measured by me.
- Either way a door re-reads the cured tip.

## Advisory
- **A1. The detectors' `verdict == "RED"` assertions cannot fail while the floor finding stands.**
  - The clean smoke regrade is already RED (`['4 over 5.0 s']` in my clean and S2 runs), so `assertEqual(got["verdict"], "RED")` in DROPPED, REORDERED and LATE holds whatever the sabotage.
  - The real teeth are the per-sequence `assertIn` checks, which bit S2 and S4.
  - By reading, not driven: a sabotage that keeps `lost` populated but drops loss from `reasons` (ac5_campaign.py:462-463) would pass while the floor is RED. The names "reds the campaign" overstate what bites.
- **A2. The module docstring understates, and one heading should not be read as red-first evidence.**
  - "Zero silent loss, and nothing else" leaves out `disposition == "admitted"` and `realized == REALIZES[shape]` (:247, :254), which are facts about the product's sealed failure causes. The smoke can go red on a change to cause recording.
  - "ENUMERATED BEFORE THE CODE" cannot be checked from history: the engine and its witnesses arrive in one commit, 12ba93369. The maker's §5 says the detectors were written after the engine's first draft.
- **A3. The law-two witness needs a git checkout.** From a `git archive` tree it fails (§8). That is right under law 2, but the module does not say so. CI checks out a repository, so this is no gate risk.
- **A4. The HostConfig sentences are loose.** The README's "the environment (… the pinned database's `HostConfig`)" and ac5_campaign.py:103-105's "as `docker inspect` reports it" both describe something the record holds per run, in `database_host_config`, as a six-field unit-converted subset (`_pins`, :495-503). It is not in `environment`, and it is not HostConfig verbatim.
- **A5. The record's location cannot be cited on the ledger as is.** When the hand moves the AC-5 row, its floor cell must cite `record=evidence/floors/…` (test_capability_ledger.py:219-220, :584-586). `evidence/ac5/` does not satisfy that.
- **A6. One commit message carries a phone-class token.** f3006617f's message holds a load-average float (class only; value withheld). Every message also carries an email-class token, in the `Co-Authored-By` trailer only. check_landing's check 5 reads added lines only (check_landing.py:767), so if the maker's commits are kept, that token enters main's history. The maker disclosed it.
- **A7. The new instrument and witness have no "NOT entered" note.** By the preamble's words neither the campaign (`evals/`, not `tools/`) nor its witness is entered. The register's practice for this borderline class is an unnumbered note (CHECKER_CHANGES.md:306, :308). The hand may want one, so the judgment is on record.

## Could not verify
- **B1's red, by a run.** `test_stranger` was not run because it is outside the named modules. Confirming it takes one call: `test_stranger.StrangerInstrument.test_source_contract_matches_actual_capture_bindings` at the tip.
- **S1, S3 and S6.** I re-drove only the pin, S2 and S4, as named. The other three rest on the maker's report.
- **The full campaign's measurement.** Not re-run (104 min). I verified only the record's internal consistency, its hashes, and the code identity at fb8772785.
- **The smoke's law-two assertions after the first.** They were not observed on the smoke (the export has no `.git`); I checked the same fields on the full record instead.
- **CI behaviour.** Python 3.12, ubuntu runner, and `--cpus 2 --memory 8g` on the runner's Docker were not run. All local runs were Python 3.14.3 on a 10-CPU Docker host.
- **The walled files.** The 43 files under the walled paths were outside my person-data subject. The delta does not touch them.
- **The first, uncommitted record** at the maker's scratch was not seen.

REFUSED
