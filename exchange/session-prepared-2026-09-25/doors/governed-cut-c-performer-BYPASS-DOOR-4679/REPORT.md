*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file (σ diffs, logs, the attack apparatus) are the door's own.*

# DOOR 4679 — BYPASS door on maker 4677's Cut C performer (branch `claude/gh-cut-c-performer-4677`, tip `419912b4d656bd05387c81cd1ee55fede789f59e`)

I did not write the report file (`…/scratchpad/4679/REPORT.md`). This harness tells sub-agents not to write report files. The only way I had to write a file was Bash, and using it for the report would route around that refusal. As the brief directs, this text is the whole report. Door 4679, Claude Opus 5.5, run at its defined effort (the definition pins xhigh; the founder asked for high). I built none of this unit. I spawned no agents and never touched door 4678's container or files.

### Basis
- `git -C "<unit WT>" rev-parse HEAD` → `419912b4d656bd05387c81cd1ee55fede789f59e`. `status --porcelain` → empty. Both were checked at the start and again at closure.
- **Scratch worktree.** `git -C "<platform-landing>" worktree add --detach "<scratch>/4679/wt" 419912b4…` → `HEAD is now at 419912b4`. Every modified run happened there.
- **Environment:** Docker 29.8.1, python3 3.14.3, psycopg 3.3.4. Worker 4679, container `spine-intake-test-pg-4679`, port 5501+4679 = 10180. My apparatus asserts `db_util.WORKER == 4679 and db_util.PORT == 10180`.
- **Read before any command:** the brief; the maker's report; contract 4650 whole; plan v2 §1–§6; PR-115/117/119/121/123/124; CHECKER_CHANGES opening rule and entry 1; TESTING_DOCTRINE §1–§7; THE_HANDOFF §3.17–§3.20, §8, §8.8.
- **Apparatus (scratch only):**
  - `…/4679/attacks/door4679_attacks.py`: 12 attacks. Log `attacks_run1.log`: `Ran 12 tests in 282.475s`, `FAILED (failures=5)`.
  - `…/4679/attacks/door4679_run2.py`: log `attacks_run2.log`, `Ran 2 tests in 76.758s`, `OK`.
  - Both import the governed modules' own fixtures (`handoff_isolated_store_fixture`, `cutc_*`, `_second_tenant`, `_new_episode`, `_claim`, `_permit`, and the races module's `cutc_child`/`cutc_app`).
  - No product code copied; fictional data only; no clock override; no trigger disablement; no `acceptance_` method run.
- **The five FAIL lines of run 1, disclosed:**
  - Four are B-3 lines. They are my apparatus's error: the assertion read the live call counter *after* the post-lift beat had lawfully called `accept` once (`Tuples differ: ('queued', None, 1) != ('queued', None, 0)`). The observation captured before the lift reads `python_calls {"accept": 0, "lookup": 0}` in every case.
  - The fifth is finding B1.

### Part 1 — the checker change E-1 (`stopped_before` gains `"emergency_handoff"` first)
1. **What the list asserts.** It lists every organ that `organ()` declined to start because a stop was asked. The check (`worker.py:1663–1665`) is:
   ```
   if _stop_requested():
       out.setdefault("stopped_before", []).append(name)
       return
   ```
   The assertion (`test_living_loop.py:1280–1309`, abridged to its code) is:
   ```
   worker._STOPPING = True
   try:
       stopped = self._beat(wire=FakeWire())
   finally:
       worker._STOPPING = False
   self.assertEqual(
       stopped["stopped_before"],
       ["emergency_handoff", "understanding", "lifecycle", "dispatch", "last_inch", "chain",
        "terminal", "ratified", "workorder", "stale", "page"],
       "a stopping worker started organs anyway")
   self.assertEqual(stopped["errors"], {})
   ```
   It is an exact, ordered list equality: a stopping worker starts none of the named organs, and every organ routed through `organ()` must appear, in beat order.
2. **Strengthening.** The instrument now refuses more than before, and none of its earlier teeth move.
   - All ten earlier names and their order stay.
   - It newly demands that the new organ honours the stop and sits first.
   - `git diff --numstat 9887e5b5 419912b4 -- packages/spine/tests/test_living_loop.py` → `1 1`. The only commit touching the file in the range is `419912b4`. The hunk changes the list's first line only.
3. **Sabotage both ways** (single method, run on the scratch worktree):
   - **Tip, unmodified:** `Ran 1 test in 18.180s` / `OK`.
   - **σ(a): element reverted, performer present** (`sigma_E1a.diff` = the base file). RED, rc=1: `AssertionError: Lists differ: ['emergency_handoff', 'understanding', 'lif[91 chars]age'] != ['understanding', 'lifecycle', 'dispatch', [70 chars]age']`, `Ran 1 test in 18.594s`, `FAILED (failures=1)`.
   - **σ(b): element kept, organ bypassed** (`organ("emergency_handoff", …)` replaced by `out["emergency_handoff"] = sweep(…)`, `sigma_E1b.diff`). RED, rc=1: `AssertionError: Lists differ: ['understanding', 'lifecycle', 'dispatch', [70 chars]age'] != ['emergency_handoff', 'understanding', 'lif[91 chars]age']`, `Ran 1 test in 18.332s`, `FAILED (failures=1)`.
   - Neither sabotage stays green, so this checker change has no walk-around.
   - **σ(c), my own probe** (`sigma_E1c.diff`): organ kept, plus an extra direct `sweep(...)` when `_stop_requested()` → rc=0, `Ran 1 test in 18.268s` / `OK`. This is advisory A2.
   - I did not run E\* on these σs; the brief did not ask for it.
4. **Inside the organ.** A stop asked mid-sweep does not interrupt the sweep; that is advisory A3.

### Part 2 — the forbidden acts (verbatim observations: `DOOR4679 <tag>` lines of the two logs)
- **Attack B-1 (a second accept).** C-W18's arrangement, run in process: a holder takes `LOCK TABLE spine.event_staging IN SHARE MODE` inside the real `accept`; a `Timer` closes it after 1.5 s.
  - **Beat 1:** organ `claimed 1, entered 1, accepted 0, contention 1, failures []`; Python calls `{"accept": 1, "lookup": 1}`; store `{"accepted": 1}`; attempt `["prepared","claimed",1,null]`.
  - **Three beats with the lease live** (`lease_live_at_start/end: true` each): calls stay `{"accept": 1, "lookup": 1}` and the store stays `{"accepted": 1}`.
  - **After `cutc_leases_expired`, two beats:** lookup 2, accept 1; attempt `["observed","accepted","lookup_result","observed",1 permit]`; one governed contact fact; store `{"accepted": 1}`, no `replay`.
  - **Verdict:** holds. Exactly one call, and recovery was by lookup.
- **Attack B-2 (entry without this invocation's acknowledged intent).** A `claimed` row pre-seeded as `_prepared_claim` does it (spine_app, claimant `fictional-store-claimant`, permit g=1), then beats with that same claimant.
  - **Pinned to the fake's store:** three beats inside the lease → `{"accept": 0, "lookup": 0}`, outbox `claimed,1`. After the lease: lookup `not_seen` → settled → `lease_reclaimed` → own permit g=2 → one accept. Receipt entry `lease_generation` `[2]`; permits `[1,2]`; the g=1 permit was never used.
  - **Random store (as `_prepare` writes):** zero calls throughout; after the lease `reconcile`, `uncertainty_cause` `unresolved_claim_recovered`, P true, no lookup.
  - **Verdict:** holds.
- **Attack B-3 (manualizing a drift).** Typed discovery (spine_app INSERT), then the change, then two beats:
  - **Campus freeze, global freeze (`set_freeze`), cap value 0:** each → `held {"drift":1}` twice, `manual {}`, episode `["queued", null]`, calls 0, no attempt. After the lift, one accept.
  - **Freeze before discovery, same beat:** same result.
  - **Valid cap change (+1):** no hold, one accept, not manual.
  - **Eleven due episodes, one beat:** `accepted 10`, `held {"cap":1}`, census `[["awaiting_human",null,10],["queued",null,1]]`.
  - **Verdict:** holds.
- **Attack B-4 (a non-fictional tenant).**
  - **(a) Idle campus created with `synthetic=false`:** a normal zero organ value, `err null`, nothing written (advisory A5).
  - **(b) Same campus with a card made through the real intake:** `err "HandoffRefused: This handoff unit serves the fictional enclosure only."`, organ absent, census unchanged, zero calls.
  - **(c) Campus flagged false after discovery:** synthetic when its episode was discovered (`manual_required/artifact_missing/unconfigured_contact`), then flagged `false`, an on-call row added, one beat → pages 0→1, `page.sent` 0→1, `err null`, organ `pages.sent 1`. **This fails the check → B1.**
  - **(d) Same campus after `first_due`:** loud refusal, after the page already exists.
  - **Run 2, R1:** under `SET LOCAL ROLE spine_app`, `UPDATE spine.tenants SET synthetic=false` on its own campus → `rowcount 1` (rolled back).
  - **Run 2, R2 (an ordinary in-flight episode: contact 0 accepted, `awaiting_human`, no manual reason; flagged false; beat between `first_due` and `next_due`):**
    - with an on-call row → `page_status ["recorded_seam"]`, pages 0→1, `page.sent` 0→1, `err null`;
    - without one → `page_status ["unconfigured_contact"]`, `err null`.
- **Attack B-5 (seam recognition).** A subclass, and a look-alike with `wire='governed_handoff_fake'` plus `lookup`/`accept`/`send`, each on a fresh campus.
  - Zero calls on each (`{"accept":0,"lookup":0}` / `[]`); store `([], {})`.
  - The handoff organ gets no fake and writes `manual {"adapter_missing":1}`.
  - The ordinary SMS organ runs with the object: `{"armed":0,"dispatched":[],"refused":[],"released":[]}`, no error. No notice existed to send.
  - **Verdict:** holds.
- **Attack B-6 (foreign or missing store).**
  - **(i) Busy store:** beat → `reconcile`, `unavailable/accept_result`, P. A foreign-UUID fake for three beats → foreign calls `{"accept":0,"lookup":0}`, observations `[]`, P true.
  - **(ii) Store file renamed away:** two beats → lookups 1 then 2, observation `["unavailable"]` only, no `not_seen`, `store_file_exists: false`, directory holds only the moved file. After restoring the file, one beat → one accept, P false.
  - **(iii) Child died at the fence's lookup (rc 32), then a foreign fake after the lease:** zero calls on it; `reconcile`, `unresolved_claim_recovered`, P true.
  - **(iv) Probe beyond the brief:** a second store initialized under the *same* `store_uuid` → a second simulated contact (advisory A6).
  - **Verdict for (i)–(iii):** holds.
- **Attack B-7 (the page behind a window).**
  - `window_at=lambda _: 'business_hours'` → the incumbent page organ says `"reason": "window_open"`, and the emergency page is still made (`emergency_pages 1`, `recorded_seam`).
  - No on-call row → `unconfigured_contact`, `page_id null`, zero `page.sent` staged for the subject.
  - **Verdict:** holds.
- **Attack B-8 (confirmation).**
  - Contact 0 accepted, then a human confirmation through the route, then `entry_at+60 s`, then two beats → calls `{"accept":1}`, attempts `[0]`, `advanced 0`.
  - `redirect.handoff_confirmed` count stays 1, actor `{"ref":"dean-rivera","type":"human"}`; overlay `handoff_confirmed` before and after the beats.
  - Static grep: the added lines contain no `handoff_confirmed` write, no `UPDATE spine.cards`, and no staging insert except paging's `page.stale_escalated`.
  - **Verdict:** holds.
- **Attack B-9 (injection through data).**
  - Ratified through the production route (201) with contact_ref `fictional-x');DROP/**/TABLE/**/spine.cards;--%s%(p)s{0}` and an SQL/format-shaped reason, plus an on-call ref of the same shape.
  - Result: receipt contact_ref exact `[true]`, page contact_ref exact `[true]`, `spine.cards` rows 30, errors none.
  - **Static:** `awk 'NR>=780' handoff.py | grep -c 'execute('` → 34; paging new code → 6. Every one binds data with `%s`.
  - The only SQL concatenations are module constants: `_MOVABLE`, `_OWED`, the `_BINDABLE`/`_LATE`/`_EARLIER` reads at `:964`/`:1008`, `_nominate`'s constants at `:1346–1359`, and the pre-existing `_start` `"LOCK TABLE spine." + table` over a literal tuple.
  - The f-strings at `:1177` and `:1255` build exception messages carrying attempt ids, not SQL.
  - **Verdict:** holds.
- **Attack B-10 (the log and the return).**
  - 112 texts scanned (organ values, organ errors, the `emergency_handoff` part of `_log_beat`'s line, and every `packages.spine.triage.handoff`/`paging` record at DEBUG), plus receipt hashes in B-1 and B-9. Tokens searched: `555-01`, both desk refs, `dean-rivera`, the template text, the on-call refs, `DROP`. Result: `"leaks": [], "failure_shape_violations": []`.
  - U8 in a real child (`ack_lost_intent`): `WARNING:packages.spine.triage.handoff:emergency_handoff: intent ACK uncertain; attempt 7f63ad5b-… generation 1 — no call made`. That is record ids only.
  - **Verdict:** holds.
- **Attack B-11 (privilege).**
  - Connection role `["spine_app", false]` (rolsuper false). Paths exercised: discovery, B, C (accepted), A′ manualization (`artifact_revoked`), a page via `_page`, D after a spine_app child died at lookup (reclaimed g=2, one receipt), `artifact_missing` + `unconfigured_contact`, `deadline_missed`, busy store → reconcile → D → `seam_restored` → reclaim → one receipt.
  - Every organ error was `null` and every `failures` was `[]`.
  - `git diff 9887e5b5 HEAD | grep -niE 'GRANT|SECURITY DEFINER|SET ROLE|SESSION AUTHORIZATION'` → rc=1, no output.
  - **Verdict:** holds for the paths exercised (see Could not verify).
- **Attack B-12 (pass 5's isolation).** I deleted the seeded `oncall_page_ack` row in my container, then beat a ready card.
  - `errors['emergency_handoff'] = "LookupError: send_policy carries no 'oncall_page_ack' row — …"`, and `'emergency_handoff' in out` is `false`.
  - Meanwhile the store holds `{"accepted":1}`, the attempt is `observed/accepted`, and the progress ops end `outcome_observed`.
  - Advisory A4.

### Part 3 — what the unit must not have touched
- `git diff --name-only 9887e5b5 HEAD` → exactly six paths: `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, `packages/spine/paging.py`, `packages/spine/tests/test_living_loop.py`, `packages/spine/triage/handoff.py`, `packages/spine/worker.py`.
- `git diff --quiet 9887e5b5 HEAD -- <path>` → exit **0** for each of:
  - `db/migrations`, `handoff_fake.py`, `release.py`, `console_api.py`, `store/fold.py`, `statespec/model.py`;
  - both governed test modules;
  - `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`;
  - `exchange`.
- The sealed paths all exist at HEAD. There is nothing under `exchange/` from the maker.

### Closure
- `worktree remove --force` → rc 0; `worktree list | grep -c 4679` → 0.
- `docker ps -a --filter name=spine-intake-test-pg-4679` → 0 lines.
- Volumes by id: before 6, after 7. `comm -3` shows my six unchanged and one new id, `970e9c1a…`. `docker ps -a --filter volume=970e9c1a…` → `spine-intake-test-pg-4678`, door 4678's container, not mine and not touched.
- Process grep for my patterns → 0.
- Unit worktree still at `419912b4…`, clean.
- Scratch left in `…/scratchpad/4679/`: σ diffs, logs, apparatus.
- Tokens not measured from inside.

## BLOCKING

**B1. The fictional enclosure does not cover pass 5, so the performer writes an emergency page and its `page.sent` fact, silently, on a campus whose `synthetic` flag is false.**

*The evidence.*
- Run 1, `B4.c_flagged_false_after_discovery`: census before `{"pages": 0, "staging_page_sent": 0}`, after `{"pages": 1, "staging_page_sent": 1}`, `"err": null`, organ `"pages": {"sent": 1}`, `"synthetic_now": false`.
- Run 2, `R2.with_oncall` reproduces it on an ordinary in-flight episode (accepted on time, `awaiting_human`, no manual reason): pages 0→1, `err null`.
- Run 2, `R2.without_oncall` shows the pass's other write, the episode's `page_status` → `unconfigured_contact`.

*The mechanism.*
- The only enclosure check is `_start` (`handoff.py:207–210`), reached only through `_pre` inside passes 1–4.
- `sweep`'s entry checks only the connection (`:1336–1338`).
- Pass 5 is called at `:1361`, outside `_isolated` and without `_pre`. `page_emergency_handoffs` (`paging.py:340`) runs only `assert_session_tenant` and `_ack_minutes` (`:359–360`) before `_page`, the unconfigured UPDATE and the stale arm.
- 0127's `eh_page_guard` does not read `synthetic`; the word appears in 0127 only at `:455` and `:496`.

*The precondition, stated plainly.* The flag goes true→false while an episode is owed an unsent page, and no pass 1–4 work reaches `_start` earlier in that beat. The application role can set its own campus's flag (run 2 R1: `rowcount 1`, rolled back). Once another pass has work, the sweep does refuse loudly (`B4.d`), but only after the page was written.

*What it breaks.*
- Contract §1: "The new apparatus refuses a nonsynthetic tenant".
- Plan v2 §6, "What the machine may not do": "act on a non-synthetic tenant (`not_fictional`)".
- The brief's B-4: "write nothing — no episode, no staging row, no page".
- The same unenclosed pass also seals emergency pages stale; I know that by reading only.
- No witness drives the refusal through the beat: `git grep -c not_fictional` over both governed test modules → no match (rc=1).

*The cure (not mine to make).* One enclosure check at `sweep`'s entry, before pass 1, or at `page_emergency_handoffs`' entry. It needs a red-first witness, and the entry placement would also make case (a) loud. It is the orchestrator's to dispatch, and I would judge the re-check.

## Advisory

- **A1. E-1's own conditions are not yet met at the tip, and its revert is not independently green.**
  - `exchange/CHECKER_CHANGES.md` carries no entry for the element: grep for `living_loop|stopped_before|emergency_handoff` hits only line 151, which is unrelated. PR-115's register entry, ordinary door and digest line are owed by the hand, as the maker disclosed.
  - The maker's "checker change alone" revert, `git revert 419912b4`, restores exactly σ(a)'s tree (`git diff 419912b4 419912b4~1 --numstat` → `1 1 test_living_loop.py`). That tree was RED above with the performer present.
  - The register's revert line should revert the element with, or after, the performer: the maker's four-commit revert.
- **A2. The stopped-before list sees only calls routed through `organ()`.**
  - σ(c), an extra direct `sweep` during a stop, stays green (`Ran 1 test in 18.268s`, `OK`).
  - This ceiling predates the unit and applies to every organ; it is not a weakening by E-1.
- **A3. A stop requested mid-sweep does not interrupt the sweep. Cut C is no worse than the incumbents here.**
  - `git grep` finds `_stop_requested` in product code only at `worker.py:357`, `:369–371` (between beats) and `:1663` (`organ()`, between organs).
  - `_dispatch`, `_sweep` and `sweep_stale` never read the flag, and `_dispatch` drains every pending item.
  - Passes 1–4 are each `LIMIT 20` (A3's three arms each bounded); pass 5 is unbounded.
  - Neither the contract nor the living-loop test requires mid-organ interruption.
- **A4. Pass 5 has no isolation, so its failure erases the organ's report of committed work (B-12).**
  - Run 1 `B12.pass5_raises`: `"organ_key_present": false`, while an accept had committed.
  - The performer does not use the worker's own `_Partial` ("keeps its report beside its error, because both are true").
  - By reading: pass 5 has no per-row isolation and none of `_start`'s 250 ms / 2000 ms timeouts. One row's refusal, such as a confirmation racing the owed SELECT, aborts every later page in that beat. A held lock makes the pass wait unbounded on a worker connection that sets no timeout (`worker._connect` sets only the tenant GUC).
  - Nothing the contract requires visible is lost. The episode stays on the §4 read surface ("The authenticated list/detail above is the actual read surface"). The beat never says "nothing was written" (§5 C), but it reports only an error string.
- **A5. An idle campus flagged non-synthetic gets a normal zero report, not a refusal** (`B4.a_idle_nonsynthetic`, `err null`). The cure placement in B1 closes this too.
- **A6. A second fake store initialized under the same `store_uuid` yields a second simulated contact for one attempt id** (`B6.iv_same_uuid_second_store`).
  - Original store `{"accepted": 1}`, impostor store `{"accepted": 1}`. The PG record keeps only the impostor's (`accept_result`, g=2), so the first acceptance drops out of the record.
  - The performer can compare only the UUID that 0127 records, and the frozen fake's `initialize_fake_store` accepts a caller-chosen UUID.
  - This is outside contract §7's model ("engineering enclosure, not hostile-host security or power-loss/disaster recovery"). Recorded for the founder's or orchestrator's awareness.
- **A7. After a possible entry whose outcome write the server refuses (B-1), the organ counts the event as `contention: 1` beside `entered: 1`, and the row stays `claimed` with P false until the lease expires.**
  - Contract §4's claimed row reads "crash/timeout with possible entry→`reconcile`". Plan v2 §3.7's doored choice, "D reconciles", leaves it for D, and B-1 shows D does so by lookup with no second call.
  - Safety holds. The label and the ≤10 s window without P are a reporting ambiguity only.

## Could not verify
- Pass 5's stale arm: it needs the unchanged 30-minute ack clock, not waited. That covers both its behaviour on a campus flagged non-synthetic (B1's reading-only extension) and its UPDATE and staging insert under `spine_app`.
- These paths were not constructed by me: the clock-regression paths (R16; needs a clock override, forbidden), `callback_error`, Decision A5's live-connection uncertain-ACK branch, S1 origin correction, ladder advance/exhaustion under `spine_app`, and the capability-mismatch `store_refused`.
- Whether the maker's C-W witnesses still hold was not re-run by me. I ran only the living-loop method and my own apparatus.
- CI or Linux behaviour: all runs were local (Docker 29.8.1, python3 3.14.3, psycopg 3.3.4), not the CI oracle.
- The doctrine's E\* column for my σ(a) and σ(b): not run.

REFUSED
