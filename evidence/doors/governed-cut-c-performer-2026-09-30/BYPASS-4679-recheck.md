*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the door did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed. The scratch files beside this file are the door's own.*

# DOOR 4679 — re-check of maker 4680's cure (PR-125 R1–R4, R6 and the maker's own stale-arm finding)

Door 4679, Claude Opus 5.5, run at its defined effort (the definition pins xhigh; the founder asked for high). I built none of this unit and spawned no agents. The harness refuses a report file, so this text is the whole report.

**I was interrupted and resumed.** A network failure stopped me at about 01:02 IST, after my measurements and closure and while I was writing this report.
- On resuming I checked every log I cite for its final summary line; each has one (table below).
- No run was in flight at the interruption, so none is void and **I re-ran nothing**.
- I re-confirmed closure by volume id and the unit worktree's tip and cleanliness (Closure, below).
- One disagreement with the orchestrator's disk measurement: `find …/scratchpad/4679/recheck -type f | wc -l` gave **22** files, measured before I wrote a new `volumes_resume.txt`, not the 37 the message states. The three newest names and times do agree with the message.

### Basis
- `git -C "<cure WT>" rev-parse HEAD` → `276fde735d2e0a0aef960a2f956c703a3ca380c2`, `status --porcelain` → 0 lines, at the start and again at resume.
- **Commits** (`log --oneline 419912b4..HEAD`): `d683da3f` (witnesses), `2360c011` (the cure), `276fde73` (the map).
- **Scratch worktree:** `worktree add --detach "…/4679/recheck/wt" 276fde73…` → `HEAD is now at 276fde73`. Pre-state: no `spine-intake-test-pg-4679` container, six volumes saved to `recheck/volumes_before.txt`.
- **Read whole:** the re-check brief; PR-125 (and PR-126); the maker's hand-back (a claim) and its brief; the cure's product diff; the maker's appended witness class and apparatus.
- **Runs cited.** Every log ends in its summary line; `ll_*` rc values are as echoed at run time.

| log | what | summary |
|---|---|---|
| `rerun_attacks.log` | my `door4679_attacks.py`, unchanged | `Ran 12 tests in 281.557s`, `FAILED (failures=4)`, rc=1 |
| `rerun_run2.log` | my `door4679_run2.py`, unchanged | `Ran 2 tests in 76.594s`, `OK`, rc=0 |
| `recheck_tip.log` | new attacks on the unmodified cured tip | `Ran 8 tests in 109.682s`, `OK`, rc=0 |
| `recheck_sigma.log` | COMMIT-fault probes (`sigma_fault_probe.diff`) | `Ran 3 tests in 35.865s`, `OK`, rc=0 |
| `ll_tip.log` | E-1 method, green | `Ran 1 test in 17.876s`, `OK` (rc 0) |
| `ll_sigma_a.log` | E-1 σ(a) | `Ran 1 test in 18.116s`, `FAILED (failures=1)` (rc 1) |
| `ll_sigma_b.log` | E-1 σ(b) | `Ran 1 test in 18.882s`, `FAILED (failures=1)` (rc 1) |

The four FAILs of `rerun_attacks.log` are the same B-3 apparatus error disclosed in my first report. The assertion reads the live call counter after the lawful post-lift beat. The observation taken before the lift reads `{"accept": 0, "lookup": 0}` for every drift case.

### 1 — my B1, re-run unchanged (every case now refused, nothing written)
- **B4.a (idle campus created with `synthetic=false`).** Census before = after = `{episodes 0, pages 0, staging_page_sent 0, staging_progress 0, attempts 0}`. Error: `"HandoffRefused: This handoff unit serves the fictional enclosure only."`. `organ: null`. The performer's tip gave `err null` here.
- **B4.b (the same campus with a card made through the real intake).** Census unchanged, the same error, `organ: null`, zero fake calls.
- **B4.c (campus flagged false after discovery, on-call row added).** Census before and after identical: `{episodes 1, pages 0, staging_page_sent 0, staging_progress 1}`. Same error, `organ: null`, `page_sent_rows: []`. On the performer's tip pages went 0→1.
- **B4.d (after `first_due`).** Census `pages 0, staging_page_sent 0`, same error.
- **R1 (run 2).** The app role can still set its own campus's flag: `{"rowcount": 1, "now": false, "after_rollback": true}`. The flag stays writable; the organ now refuses it.
- **R2 (in-flight episode; campus flagged false; beat between `first_due` and `next_due`).**
  - With an on-call row: census at flip `{page_status ["not_due"], pages 0, staging_page_sent 0}`, after the beat identical.
  - Without one: the same.
  - Both: `err` is the enclosure sentence, `organ null`, `still_before_next_due true`. On the performer's tip these wrote a page and `unconfigured_contact` respectively.
- **B12 (the `oncall_page_ack` row removed).** The report now sits beside the error: `organ_key_present: true`, organ `accepted 1, claimed 1, entered 1, failures []` with no `pages` key, and `err "LookupError: send_policy carries no 'oncall_page_ack' row — …"`.
- **Every other attack of the first round behaves as before:**
  - B-1: one accept, recovered by `lookup_result`.
  - B-2: no calls inside the lease.
  - B-5: seam-shaped objects that are not the concrete fake get zero calls.
  - B-6: no lookup on a foreign store; no file re-created.
  - B-7: page made behind a window; `unconfigured_contact` with no `page.sent`.
  - B-8: no new contact after confirmation.
  - B-9: injection-shaped refs stored exactly.
  - B-11: every organ error `null` and failures `[]` under `spine_app`.
  - B-10 scan: `{"texts_scanned": 112, "leaks": [], "failure_shape_violations": []}`.

### 2 — the cure, attacked
**(a) The enclosure at every flip point.** I used my own watching connection (`gr.cutc_watch`). Its hooks act only while the watched connection is autocommit and idle, except F5 (see there).
- **Before the beat.** B4.c, R2 and E(i) below: refused at entry, organ absent, nothing written.
- **F2: after the entry check, before pass 1** (flag flipped just before pass 1's nomination; a card awaits discovery).
  - `fired [1]`, `err` the enclosure sentence.
  - The organ is present with every count 0 and no `pages` key (a `_Partial` report beside the error).
  - Census before = after, all zeros.
  - **Verdict:** holds.
- **F3: between two pass-5 rows** (flipped at the second BEGIN after pass 5's nomination).
  - Census `pages 0→1`, `page_sent 0→1`, `first_row_paged true`; the second row was not paged.
  - Organ `pages {"sent": 1, …}` beside the error; `failures []`.
  - **Verdict:** holds.
- **F5: inside a pass-5 transaction** (the hook starts a flipping UPDATE while row 1's transaction holds `PRE`/`ROWS`, and waits until `pg_locks` shows it queued).
  - `flip_waited_on_the_transaction: true`: the SHARE lock on `spine.tenants` holds the flag stable for the whole write.
  - Row 1 paged, row 2 refused: `paged 1`, `synthetic_now false`, `err` the sentence.
  - **Verdict:** holds.
- **Between the owed loop and the stale arm: by reading only.** A stale page needs the unchanged 30-minute clock. `_page_stale` begins with `_pre`, which reads the flag under the SHARE lock on `tenants`.
- **Every write site of the organ.** `awk 'NR>=780 && /conn\.transaction\(\)/ {getline nxt; print NR-1": "nxt}' handoff.py` prints 11 transaction opens, each followed immediately by `_pre(cur, …)`. `load_authority` contains no `INSERT`/`UPDATE`/`DELETE` (grep count 0). No write in the organ escapes `_pre`'s check.

**The entry check itself** (`E.entry_check`):
- **(i) No tenant row:** the enclosure sentence, organ absent.
- **(ii) A NULL flag:** cannot exist (`UPDATE … synthetic=NULL` → `NotNullViolation 23502`).
- **(iii) Session set to campus A, beat asked for campus B** (both synthetic, both owing a page): `ValueError: the session's tenant is … and this work is for …`, organ absent, `A_unchanged true`, `B_unchanged true`.
- **(iv) An unreadable session tenant:** `ValueError: this session's app.tenant_id is not a readable tenant id (InvalidTextReprese…`, organ absent, nothing written.
- **Verdict:** each is a plain entry refusal that writes nothing. The entry read can be raced, but every later write re-reads the flag under a lock (F2, F3, F5).

**R2 — lock order and deadlock.**
- **By reading.** `_page_owed` and `_page_stale` take `_pre` (the contract's table SHARE locks in §5 order, then heads/revocations SHARE), then `_rows` (card, head, episode, outbox/attempt `FOR UPDATE`), then write `spine.pages` and `spine.event_staging`. That is the same order passes 1–4 already use.
  - `claim_handoff` takes operators and tenants SHARE (a subset, in order), then the card, then the episode.
  - The incumbent confirmation locks the card first (`UPDATE spine.cards`), then stages, and the mirror then locks the episode and outbox rows.
  - The incumbent stale arm locks only the page row, and `event_staging` carries no card FK (`0002:158–160`).
  - I found no reverse edge. Any wait is bounded at 250 ms by `lock_timeout` on the performer's side.
- **Driven: two `spine_app` workers, one campus, three late queued episodes, started on a barrier.**
  - Store `{"accepted": 3}`, 3 receipts, 3 pages, 3 `page.sent`.
  - Progress: `deadline_missed 3`, `outcome_observed 3`.
  - w1 `{claimed 1, accepted 1, deadline_missed 3, pages.sent 3}`, w2 `{claimed 2, accepted 2}`; both `contention 0`, `failures []`, `err null`.
  - `deadlock_seen: false`; both threads finished.
- **Verdict:** holds. Limit in A5.

**R3 — per-row isolation.**
- **R3a (three owed episodes X, Y, Z).**
  - Setup: a holder locks X's episode row (a Timer releases it at 15 s), and Y is confirmed through the route after the nomination and before the first BEGIN (`confirm_status 200`).
  - `returned_before_release: true`, `contention 1`, `pages {"sent": 1, …}`, `failures []`, `paged_is_z_only: true`.
  - Phases: X `manual_required`, Y `human_confirmed`, Z `manual_required`.
  - The confirmed row was seen under the re-read and not paged.
- **R3b (on-call contact changed after the configuration read).**
  - `failures [{"episode_id": "30d2d33b-…", "error": "CheckViolation"}, {"episode_id": "62fa01c1-…", "error": "CheckViolation"}]`, `failure_ids_are_the_episodes: true`, `pages.sent 0`, `err null`.
  - The next beat paged both: `sent 2`; census `pages 2`.
- `SHAPES []` over every re-check beat: failures carry record ids and type names only.
- **Verdict:** holds.

**R4 — the report beside the error.**
- **Entry refusals are plain errors with no report:** B4.a, B4.b, B4.c, R2, E(i), E(iii), E(iv), all `organ absent`.
- **Escapes after entry carry the report:** F2 (zeros), F3 (`pages.sent 1`), B12 (`accepted 1`).
- **By reading, three other routes:**
  - `_handoff` re-raises plainly only when the report is empty or the connection is closed; the world path is unchanged by design.
  - Anything that is neither `HandoffRefused` nor `psycopg.Error` escapes `_isolated` and becomes `_Partial`.
  - An exception escaping a pass 1–4 nomination skips pass 5 for that beat (A4).
- **A partial report can claim work that rolled back** (S3, below) → A2.

**R6 — the close of the caller's connection. It is reached only by a genuinely uncertain acknowledgment.**
- **By reading.** `_unless_idle` has exactly two callers (`git grep -n _unless_idle` → `handoff.py:1218`, `:1297`). Both sit behind `if not body_done or (exc.sqlstate and not conn.closed): raise`. So only a COMMIT error with **no SQLSTATE** on a connection that is still open and not IDLE can close it. Every server refusal carries a SQLSTATE and re-raises to `_isolated` first.
- **Driven by genuine server-side COMMIT refusals** (the scratch-only fault hunk `sigma_fault_probe.diff`, four hunks: a helper plus calls just before `body_done` in `_intent` and `_enter`, and after `_page` in `_page_owed`). Throughout, `_unless_idle` was wrapped with a counter.
  - **B's COMMIT refused 23505** (deferred UNIQUE): `conn_closed false`, `conn_status IDLE`, `unless_idle_called []`, `failures [{"episode_id": …, "error": "UniqueViolation"}]`, no attempt, no other organ errors. The next beat made one accept.
  - **B's COMMIT refused 55P03** (deferred trigger waiting on a held advisory lock past `lock_timeout`): `contention 1`, `unless_idle_called []`, the connection IDLE and open.
  - **The fence's COMMIT refused 23505 and 55P03, after a real accept:** `unless_idle_called []`, the connection IDLE and open, the row `prepared/claimed`. After the lease, both recovered by `lookup_result` with `{"accept": 1}` in all.
  - **A 3-second deferred trigger at either COMMIT is not cancelled:** the COMMIT succeeded (`claimed 1, accepted 1`). So a 57014 at COMMIT did not occur in this construction, and that path stands by reading only (A3).
- **Positive control and reconnection, driven through `run_forever`.** I patched `_connect` so its first connection is the maker's `CutCUnsentCommit`, withholding the fence COMMIT.
  - `unless_idle_saw ["INTRANS"]` (once).
  - Beat 1 `raised "OperationalError: the connection closed during the emergency_handoff organ"`; `connects 2`.
  - Beat 2 returned `recovered 1`; attempt `observed/accepted/lookup_result`; `{"accept": 1, "lookup": 2}`; store `{"accepted": 1}`; 30.6 s, the unchanged 30 s backoff.
- **Verdict:** no ordinary refusal can close the worker's connection, and the world path reconnects.

**B-9, B-10 and B-11 over the cure's diff.**
- **Privilege:** `git diff 419912b4 276fde73 | grep -niE 'GRANT|SECURITY DEFINER|SET ROLE|SESSION AUTHORIZATION'` → rc=1, no output.
- **SQL:** the cure adds 8 `execute(`/`_nominate(conn` lines; every one binds data with `%s`. The only concatenations are the module constants `_CURRENT` and `_PAGE_OWED`. The one new f-string is `_handoff`'s `_Partial` message, not SQL.
- **Log and return:** the B-10 scan above found no leaks; the two-worker drive (R2) ran under `spine_app`.

**(c) The maker's finding: the incumbent `sweep_pages` stale arm.** The bytes (`paging.py:110–150`) select every overdue, unacknowledged, unsealed page of any `subject_kind` and seal it with no enclosure check and no `ROWS`. My judgment: **a residual for the amendment queue (E-21), not blocking this unit** (advisory A1). Reasoning from the bytes only; the 30-minute clock was not waited and not shortened.
- **The writer is incumbent code the unit may not change.** The cure only moved pass 5 out of `paging.py`: AST `cmp` shows `_page`, `sweep_pages` and `_ack_minutes` byte-identical at both tips. The reach is identical at `419912b4`, so the cure did not introduce it.
- **What it writes is narrow.** It seals a page created while the campus was synthetic, and stages `page.stale_escalated` with `cascade: none_configured`. It calls no contact, moves no episode and creates no page. It runs only when a window seam is configured.
- **The double reach is safe.**
  - The emergency organ runs first in the beat.
  - Both UPDATEs are conditional on `stale_sealed_at IS NULL`, under the page row lock.
  - `eh_page_guard` refuses a second seal (0127:1440–1443).
  - The deferred `zz_eh_page_complete` admits exactly one `page.stale_escalated` per page (0127:1820).
  - So at most one fact per page.

### 3 — the checker change E-1 on the cured tip
- **Tip:** `Ran 1 test in 17.876s`, `OK`.
- **σ(a)**, the base list (`sigma_E1a_cured.diff`, numstat `1 1`): `AssertionError: Lists differ: ['emergency_handoff', 'understanding', 'lif[91 chars]age'] != ['understanding', 'lifecycle', 'dispatch', [70 chars]age']`, `FAILED (failures=1)`.
- **σ(b)**, `out["emergency_handoff"] = _handoff(…)` bypassing `organ()` (`sigma_E1b_cured.diff`, numstat `2 3`): `AssertionError: Lists differ: ['understanding', 'lifecycle', 'dispatch', [70 chars]age'] != ['emergency_handoff', 'understanding', 'lif[91 chars]age']`, `FAILED (failures=1)`.
- Each σ was restored and the tree re-checked clean (`status --porcelain` → 0).

### 4 — what the cure must not have touched
- `git diff --numstat 419912b4 276fde73` names exactly five paths:
  - `ARCHITECTURE_MAP.md` 2 3
  - `packages/spine/paging.py` 0 91
  - `packages/spine/tests/test_governed_handoff_races.py` 449 0
  - `packages/spine/triage/handoff.py` 175 16
  - `packages/spine/worker.py` 21 2
- By that whole-diff numstat, every migration, the fake, `release.py`, `console_api.py`, `store/fold.py`, `statespec/model.py`, `test_governed_handoff.py` and the sealed set are byte-identical.
- The races diff is additions only: one hunk `@@ -1574,3 +1574,452 @@`, no removed lines, on a 1576-line base.
- `paging.py` equals its 9887e5b5 bytes (`git diff --quiet 9887e5b5 276fde73 -- packages/spine/paging.py` → 0), and imports nothing of `triage.handoff`.
- **AST extraction and `cmp` at 419912b4 and 276fde73:**
  - `_page` 2278 bytes, sha256 `281df6f06f1532f6` at both, `cmp` rc 0;
  - `sweep_pages` 8054 bytes, `65eed30c7ebf13c4` at both, rc 0;
  - `_ack_minutes` 544 bytes, `3f18816e48c5e689` at both, rc 0.

### Closure (re-confirmed after the resume)
- Scratch worktree removed: `worktree remove --force` rc 0; `worktree list | grep -c 4679` → 0.
- `docker ps -a --filter name=spine-intake-test-pg-4679` → 0 lines.
- **Volumes by id.** `comm -23 before resume` → 0 lines, so all six pre-state ids are present. The one id added since, `5207f38b…`, belongs to `spine-intake-test-pg-4678`, not mine and not touched.
  - At my first closure (00:56:57) the extra ids were `016d2193…` (4678) and `c9e22758…` (`spine-intake-test-pg-4686`), both others' containers.
- My processes → 0.
- The unit worktree is at `276fde735d2e0a0aef960a2f956c703a3ca380c2`, clean (`status --porcelain` → 0).
- Tokens were not measured from inside.

## BLOCKING

**None.**

## Advisory

- **A1. The incumbent `sweep_pages` stale arm can seal an `emergency_handoff` page stale on a campus flagged non-synthetic.** Judged a residual for E-21, the enclosure at the store (`eh_context` or `eh_page_guard` refusing a non-synthetic tenant), not a block on this unit.
  - The reasons are in §2(c): incumbent bytes the unit is forbidden to change (E-5), identical at 419912b4, and a narrow write.
  - The double reach is safe by reading.
  - E-21's unit should carry the stale arm's witness, which needs the 30-minute acceptance.
- **A2. A partial report can claim work that rolled back.** Probe S3 refused the COMMIT of `_page_owed` (23505).
  - The organ reported `pages {"sent": 1}` beside `failures [{"episode_id": "7944adea-…", "error": "UniqueViolation"}]`, while the census shows `pages 0, page_sent 0`.
  - This matches R7's own definition ("a COMMIT refused afterwards leaves it counted"). The durable record is truthful and the failure names the same id.
  - R7's conformance is door 4678's to judge.
- **A3. `statement_timeout` does not bound deferred work at COMMIT.**
  - A 3-second deferred trigger let both B's and the fence's COMMIT succeed (S1 and S2 `timeout`: `claimed 1, accepted 1`).
  - Contract §5's 2000 ms bound therefore does not reach COMMIT-time triggers. That holds for every transaction and predates the cure.
  - A 57014 at COMMIT is not produced by this construction; that branch of R6 stands by reading.
- **A4. Pass 5 still follows passes 1–4 in one Python call.** An exception escaping a pass 1–4 *nomination*, which runs outside `_isolated`, skips pass 5's pages for that beat. It is now reported beside the error.
  - This ordering predates the cure (its only nomination change is `_CURRENT`).
  - By reading only; whether any nomination can raise repeatedly is not established.
- **A5. The two-worker drive shows no deadlock, but measured `contention 0` in both workers.** So no lock wait exceeded 250 ms, and overlap is shown only by the split of work (w1 made the deadlines and pages, w2 two of three accepts). The lock-order conclusion rests on reading plus that one run.

## Could not verify

- The stale path of pass 5 (`_page_stale` under `PRE`/`ROWS`, its isolation, and its behaviour on a flagged-false campus), and the incumbent stale arm's reach: both need the unchanged 30-minute `oncall_page_ack` clock. By reading only; no acceptance method was run.
- Whether real psycopg/libpq ever reaches "open, not IDLE, no SQLSTATE" on its own. I drove it only through the maker's `CutCUnsentCommit` apparatus, and the maker also lists this as not established.
- R5 and R7 conformance, and the maker's ten witnesses: door 4678's. I did not re-run the witness class.
- CI/Linux behaviour: local Docker, python3 3.14.3, psycopg 3.3.4 only. The E\* column for my σs was not run.

SAFE
