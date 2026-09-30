*Saved by the orchestrator from door 4746's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# DOOR 4746, re-check of DL-1's cure at `093314c0` (ledger row G-A3; cure maker 4794)

## Basis
- **Who.** Door 4746, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high; I ran as defined.
- **I made none of this.** Maker 4794 wrote both cure commits. My earlier refusal (B1) and advisories A11 and A13 are what it cures. Where the cure uses my own suggested wording, I judge that wording afresh (item 1).
- **What is judged.**
  - `093314c0e658987828ba921c34f4f9c903385780`, tree `06d0f05b6a834f16ab6c22eff2d99f0180470637`.
  - It is two commits on `c3e62e5c`: `2b474377` (A11) and `093314c0` (B1 and A13).
  - The branch `claude/dl1-delivery-matrix-cure-4794` was read from W2's object store only. I never opened or touched the maker's worktree.
  - C was at `7ade9f17`.
- **Where I ran.** My own detached worktree at `<S>/4746/wt`, made from W2 at `093314c0`, and removed at the end. Worker 4746, container `spine-intake-test-pg-4746`, one container, sequential runs.
- **Clock** (`date`, the machine's clock, IST): Thu Oct 1 03:32:55 at the start, 03:41:26 at closure. load1 ranged 9.2–19.2 because other agents were running.
- **Environment:** Python 3.14.3, psycopg 3.3.4.
- **What I read.**
  - Whole: the coordinator's charge, the maker's REPORT.md, both commit messages, and the `c3e62e5c..093314c0` diff.
  - In part: SMS-1's plan errata (C `…/sms-accept-rung-INV-4749/SMS1-PLAN-ERRATA-1.md`), W-5 at lines 219–238; and the tip's lines 636–641 and 725–765 of the test, and 60–64 of the model.
- **Two slips of my own, disclosed:**
  1. **A cmp status I printed was not cmp's.** My script `r3_sigmas.sh` printed `cmp=$?` inside an `echo` after a command substitution, so the value it printed was the substitution's status. Those printed values are void. I re-ran one `cmp` per line on the saved applied diffs; the results are in item 2.
  2. **A network call outside my walls.** I ran `git -C "<W2>" ls-remote --heads origin` once. It was a read-only query of the remote, but my walls say no network. Its output, filtered for `cure-4794`, was 0 lines, with stderr discarded, so whether it reached the network is not established. I wrote nothing anywhere. The local check `git branch -r --contains 093314c0` also gives 0 lines.

## Findings, by the re-check's charges

### 1. B1: cured
- **The three comments now read:**
  - model header, lines 20–21: "… not canon's evidence table; whether the SMS accept rung matches canon's table is not what these witnesses can see."
  - `ACCEPT` comment, model lines 60–63: "The accept rung the send path records as built (`send.py`). It is neither canon's evidence table nor ruling 71, which chose the channel pair. When the send path's SMS rung changes, this constant and the SMS branch of `expected()` change with it."
  - test header, lines 23–25: "… not canon's evidence table; whether the SMS accept rung matches canon's table is not what these witnesses can see."
- **Checked with a tokenizer over every comment and docstring in both files.**
  - "open question", "pending" and the number 161 appear nowhere.
  - No comment or docstring names the SMS rung's value. `gateway_accepted` and `dispatched` appear only in code.
  - The remaining SMS mentions are "SMS/email fake wires" (the old sentence, now quoted and corrected), "ruling 71's sms and email", "the SMS accept rung is the model's ACCEPT, as built" (test:833), and the ceiling and crowd comments. Each is true whichever rung the send path records.
- **They stay true after SMS-1.** W-5 says SMS-1 changes "the model's `ACCEPT["sms"]` value; `expected()`'s SMS branch; a comment only if the cure's wording still names the old rung". Its first red is `('gateway_accepted', True, True) != ('dispatched', True, True)`, so SMS-1 will record `dispatched`.
  - None of the three comments names a rung, so each remains true when `ACCEPT["sms"]` becomes `dispatched`.
  - One reading to watch, on my own wording: once the send path follows canon, "It is neither canon's evidence table" is true as provenance but could be misread as saying the value differs from canon. See A14.

### 2. A11: cured
- **The mechanism** (test lines 725–752): per channel, for each of the eight `STATES`, one row is placed by the existing `_insert`, then given an accept moment, a first fetch, a fetch count and a deferral. All 19 probes then run on that row under `subTest(channel, origin, write)`.
  - The 19 probes are 8 history columns plus 11 guard writes; `GUARD_PROBES` gains `("counted forward only", "fetch_count = 0")`.
  - The observation line, both channels: `"probe_origins": 8, "probe_writes": 152, "probes": 19`. That is 304 writes over both channels.
- **The whole module at the tip:** `label=r3-tip-matrix head=093314c0 dirty=0 exit=0 wall=65.0s load1=19.17 | Ran 16 tests in 64.617s | OK`.
  - The sequence tallies are unchanged: sms `moved 723, same fact 564, refused 1362`; email `moved 1031, same fact 1254, refused 575`; `cells 12` each.
  - The pair matrix reads `admitted 19, refused 53` per channel, and the named conditions `asserted 0`.
- **My own sabotages, re-derived from my own diff files** in `<S>/4746/sigma/`. Each applied diff matches its file with one `cmp` per line: exit 0. Each was restored afterwards, with porcelain 0.
  - **D2** (`430d3552…`): `label=r3-D2 head=093314c0 dirty=1 exit=1 wall=22.0s load1=13.66 | Ran 1 test in 21.680s | FAILED (failures=17)`
    - 16 reds at line 750: `None != "delivery %: who was messaged, on what ch[263 chars]ange"`.
    - 1 red at line 764, the HISTORY census.
  - **D3** (`11806bae…`): `label=r3-D3 … | Ran 1 test in 21.847s | FAILED (failures=32)`
    - 32 reds at line 750: `None != 'delivery %: the first fetch already happ[46 chars]ated'`.
  - **D4** (`eee3eb0e…`): `label=r3-D4 … | Ran 1 test in 20.500s | FAILED (failures=7, errors=32)`
    - At `origin='queued'` on both channels, 3 reds at line 750: `channel` is refused under the CHECK's name (`'delivery_projections_channel_check' != "delivery %: who was messaged…"`), and `created_at` and `delivery_id` are admitted (`None != …`).
    - 1 red at line 762, the refusal-name census.
    - 32 `TypeError: cannot unpack non-iterable NoneType object` at line 640 (`_state`), reached from line 739. These are the cascade in item 4.
  - **D5** (`5c5fe009…`): `label=r3-D5 … | Ran 1 test in 20.473s | FAILED (failures=16)`
    - 16 reds at line 750: `None != 'delivery %: fetches are counted forward only'`.
  - D4 and D5 were both green at `c3e62e5c` in my delta pass. They are red now.
- **Maker 4733's five sabotages, re-driven:**
  - **σ1** (`914ce66c…`, `cmp` 0): `… | Ran 1 test in 19.749s | FAILED (failures=3)`. Reds at line 705 ×2 and line 760.
  - **σ1b** (`682feb8e…`, `cmp` 0): `… | Ran 1 test in 20.494s | FAILED (failures=32)`. Reds at line 750 ×32 (`the accept moment was %`).
  - **σ2** (`cf3ef9a0…`, `cmp` 0): `… | Ran 1 test in 19.728s | FAILED (failures=1)`. Red at line 811 in `_walk`, via line 862.
  - **σ3** (`3c9b01e4…`, `cmp` 0): `… | Ran 2 tests in 21.293s | FAILED (failures=23)`. 22 reds at line 715, and one at line 788 in `held`.
  - **Seam control** (`6a06f351…`): `… | Ran 1 test in 19.208s | FAILED (failures=1)`. Red at line 885.
    - Its applied diff is `cmp` 1 against the file. `diff` shows only the `index` line and the hunk header (`@@ -67,7` against `@@ -51,7`) differ, because the model grew above the hunk. The body is identical, as the maker reported.
  - Every restore left porcelain 0.
- **Instrument runs at the tip:**
  - `label=r3-suite-integrity head=093314c0 dirty=0 exit=0 wall=37.7s load1=9.98 | Ran 6 tests in 37.534s | OK`
  - `label=r3-fictional-register head=093314c0 dirty=0 exit=0 wall=12.2s load1=9.22 | Ran 13 tests in 12.087s | OK`
  - `python3 -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

### 3. A13: as asked
- Model lines 16–19 now read: `Correcting "Ruling71 ... selects SMS/email fake wires and their accept states" above: … so ACCEPT below is the send path as built, not ruling 71's.`
- The quote is faithful to lines 5–6, which read "Ruling71 (2026-09-24) selects SMS/email fake wires and their accept states". The `...` stands for the elided date.
- It is ASCII, in the file's own quote style, and now names its target. "Not ruling 71's" is the maker's Departure 3; it is true and stays true after SMS-1.

### 4. The maker's Departures 2 and 6
- **Departure 2: sound. No probe is vacuous and no guard is masked.**
  - The setup sets `accepted_at = COALESCE(accepted_at, now())` on the origin row. It fills a NULL accept moment only at the five origins where `_insert` left it NULL; at `dispatched`, `gateway_accepted` and `carrier_delivered` it keeps `_insert`'s value.
  - Filling from NULL is lawful under 0089, whose guard is `OLD.accepted_at IS NOT NULL AND …`. The setup therefore passes the trigger. If a stricter law refused it, the setup would raise and the test would go red.
  - Without the setup, the accept probes at those five origins would change nothing (`NULL + interval` is NULL) and could not bite.
  - Measured: σ1b reds 32 times, forward and NULL writes at all eight origins × 2 channels. So the accept probes bite at the five origins the setup filled too.
  - No guard's refusal depends on a NULL `OLD` value. Each probe changes exactly one column, and `_refusal` demands that exact guard's name, so another guard's refusal cannot stand in for it.
  - The setup's lawful fills (from NULL) are not claimed as witnessed by these probes. The sequences witness the product's own fill: the landing check asserts `accepted_at` after an accept.
- **Departure 6: acceptable under the doctrine, not a finding.**
  - Under D4, the admitted `delivery_id` rewrite loses the queued row, and the remaining 16 probes per channel on that row error at `_state`.
  - The test is red at its named assertion first, and the errors add reds, never greens. Nothing reads green because of the cascade. Other origins' rows are separate rows and are unaffected.
  - The cost is diagnostic only: under D4, the probe for the very case D4 names (the queued row's `endpoint`) is among the errored ones, not the failed ones.
  - The maker's reasons for rejecting its two cures hold:
    - `force_rollback` would make the row-unchanged assertion vacuous;
    - a fresh row per probe would add 304 inserts.
  - A free cure exists: A15.

### 5. Instruments: none moved
- `git diff --name-only c3e62e5c 093314c0` and `git diff --name-only aec4670b 093314c0` each list only `packages/spine/tests/delivery_receipt_model.py` and `packages/spine/tests/test_delivery_receipt_matrix.py`.
- `git diff --quiet c3e62e5c 093314c0 -- tools evals db .github`: exit 0.
- `tools/stranger_sources.json` has 0 lines naming either file. No census anchor, no sealed file, no canon file, nothing under `exchange/`, `evidence/` or `session/`.
- The module's own four pins are unchanged: the state CHECK, `prosrc`, a probe for every RAISE (now 19 probes, still one set), and 144 pairs.

### 6. Rule 36
- A grep of both files at the tip for `161`, `ruling 16x`, "carrier's delivery report" and "provider's accept" printed no line.
- Of both commit messages, one line matches ruling 161's subject. In `093314c0`: "three landed comments called the SMS accept rung the founder's open question, and he answered it on 2026-09-30, so each was false of the bytes as they would land."
  - It cites neither the ruling's number nor its content, only the fact that he answered.
  - The `Landing-Basis` trailers cite ruling 149 only. See A16.

## What a person sees
Nothing. The unit renders no member or operator sentence and touches no surface.

## BLOCKING
**None.**

## Advisory
*(A1 to A13 are from my earlier two reports. A1, A5, A6, A7 and A12 remain the landing's and SMS-1's, as PR-188 (3) and the charge say. B1, A11 and A13 are cured above.)*
- **A14. Make the `ACCEPT` comment's provenance unambiguous for after SMS-1.** Once the send path follows canon's table, "It is neither canon's evidence table nor ruling 71" can be misread as saying the value differs from canon. W-5 leaves the comment alone, because it names no rung.
  - Cure (SMS-1's, or now): "It is taken from the send path (`send.py`), not from canon's evidence table or ruling 71, which chose the channel pair."
  - This is my own earlier wording, and it is true as written.
- **A15. Order the probes so a lost row cannot hide the others (Departure 6).** Run the two probes that move the row out of `_state`'s sight, `delivery_id` and `tenant_id`, after every other probe on that row.
  - Then under D4, the queued row's `endpoint`, `recipient_ref`, `notice_id` and `page_token` are each evaluated and named before the row can be lost.
  - It is one ordering change, with no new rows and no weakened assertion.
- **A16. Keep the answer sentence out of the landing body until the ruling is on `main`.** If the landing body carries `093314c0`'s "he answered it on 2026-09-30", it rests on an answer recorded only in C's rulings file. Either keep it out of the landing body until a rulings file carrying that answer is on `main` (rules 36 and 38), or cite that file once it is.

## Could not verify
- **Doctrine S2.** No E\* test was run under any sabotage, so KEEP against REDUNDANT is not established.
- **CI.** Python 3.12 on Linux was not run.
- **Seconds added by the 304 writes.** Not measured by me: my only tip run was at load1 19.17. The maker's paired samples at load1 5.97–20.91 could not separate the cost from load.
- **After SMS-1.** That the comments stay true is established by reading W-5 only, not by running SMS-1.
- **Store tenancy.** RLS as `spine_app` is not exercised, because the tests run as the superuser.
- **Whether the branch is on origin.** Only the local check stands (`git branch -r --contains` → 0 lines). My `ls-remote` output is disclosed above and not relied on.

## Closure
- **Scratch worktree.** At `093314c0`, porcelain 0; `git worktree remove` exited 0; `worktree list` shows no 4746 path.
- **Container and port.** `spine-intake-test-pg-4746` was removed with its volume by `db_util.stop_db` at each class cleanup. `docker ps -a --filter name=spine-intake-test-pg-4746` → 0 lines; port 10247 has no listener.
- **Processes.** No process of mine is running.
- **Volumes.** The dangling volumes are one from 2026-09-12 and three from 2026-09-15. None is from today, so none is mine.
- **New scratch, only under `<S>/4746/`:** `r3_sigmas.sh`, `runs/r3-*`, and `sigma/r3-*-applied.diff`.
- **Walls.** The one wall I breached is the network: a read-only `git ls-remote`, disclosed in Basis. No product byte, no push, no `gh`, no walled path, no other agent's container, and fictional data only.
- **Harness refusals:** none.

SAFE
