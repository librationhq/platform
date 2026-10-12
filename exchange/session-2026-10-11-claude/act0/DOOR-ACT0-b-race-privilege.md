**Report file:** I did not try to write `exchange/session-2026-10-11-claude/act0/DOOR-ACT0-b-race-privilege.md`. My harness tells sub-agents not to write report .md files, and memory note `libration-subagent-report-files-refused` records the same refusal. The full report is below; please save it verbatim.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

# DOOR-ACT0-b: races, locks, privileges and refusal paths (door 4881, second vantage)

**Subject:** `claude/act0-product-4870` at tip `a9294a148fdc7b1eea98232729044e61fd8b5859`, four commits on `150d47a78`.
**Clock:** IST, read from `date`, last reading 04:54:41.
**How I worked:** every probe ran in a `git archive` export of the tip under `scratchpad/4881/export/`. I removed the walled directories from that export without opening them. Every run used `PYTHONDONTWRITEBYTECODE=1`, and the export holds 0 `__pycache__` (`find … | wc -l` → 0).
- **Container:** `spine-intake-test-pg-4881`, port 10382, PostgreSQL `18.6`, `deadlock_timeout` `1s`. `schema_migrations` → `(128, '0128')`. It has since been removed: `docker ps -a` lists only `-1019` and `-732`.
- **Scripts:** `probes/p1_sql.py`, `p2_terminal.py` (a subclass of the accepted witness that runs only its own `test_X*` methods), `p3_flip_first.py`. Their outputs are in `out/*.txt`.

## Mandate answers

**1. Lock order and deadlock.**

The enumeration (`git grep -n -i 'FOR UPDATE\|FOR SHARE\|FOR NO KEY UPDATE\|FOR KEY SHARE\|UPDATE spine.tenants' -- packages/spine db/migrations ':!packages/spine/tests'` gave 83 lines). I also searched for split-line clauses and for `update … tenants` / `tenants set`. The statements that lock or write a `spine.tenants` row in a mode that conflicts with `FOR SHARE`:
- 0127:495 (`eh_artifact_prepare`) and 0127:600 (`eh_revocation_prepare`). Both are FOR UPDATE, preceded only by table locks.
- triage/handoff.py:277 (`ratify_artifact`) and :313 (`revoke_artifact`). Both are FOR UPDATE and are the first row lock in their transactions.
- 0127:1181 (`eh_budget`), 0127:1276 (`eh_outbox_guard`, claim branch) and 0127:1347 (`eh_permit_guard`). All FOR UPDATE.
- worker.py:1691, the `_mark_beat` UPDATE. It runs autocommit and takes no card lock.

The table-level `LOCK TABLE spine.tenants IN SHARE MODE` (0127:272, handoff.py:216 and :752) is compatible with the terminal's ROW SHARE.

**One path does take the card row first and then the tenants row in a conflicting mode: the handoff performer's `_intent`.**
- `_rows` takes the card FOR UPDATE (triage/handoff.py:1183 → :953).
- The outbox claim at :1225 fires `eh_outbox_guard`: card FOR UPDATE at 0127:1228, then tenants FOR UPDATE at 0127:1276, then `eh_budget` at 0127:1277.
- The permit insert at :1228 fires `eh_permit_guard`: `eh_current_epoch` at 0127:1342 takes the card at 0127:436, then tenants at 0127:1347.
- The terminal takes the opposite order. `require_enclosure` reads `FOR SHARE` (enclosure.py:76, called at worker.py:1612–1617), and then `commit_action` → `_real_state` takes the card `FOR NO KEY UPDATE` (route/apply.py:93–95).
- No other card-lock holder touches a tenants row. `route/apply.py:95`'s callers never UPDATE tenants. The staging trigger returns early for `verification.unobtainable` (0127:1668–1690). `claim_handoff` takes only table SHARE on tenants (:752) before its card lock (:765).

**When it is reachable.** `sweep`'s only caller is `worker._handoff` (worker.py:1706). That organ runs in the same beat and on the same connection as the terminal, and before it (worker.py:1783 vs 1811), so one worker per campus cannot deadlock with itself. The cycle needs a second process running the performer on the same campus and the same card.

**Driven on my container.** The real `_terminal` ran under the witness fixture, paused after taking FOR SHARE. Connection B took the card FOR UPDATE, then tenants FOR UPDATE.
- **X1 (no lock_timeout).** `pg_stat_activity` showed the terminal waiting on B (`('Lock', [1021])`) and B waiting on the terminal (`('Lock', [984])`). PostgreSQL's verdict on B, verbatim: `DeadlockDetected after 1.005s: deadlock detected / DETAIL: Process 1021 waits for ShareLock on transaction 996; blocked by process 984. / Process 984 waits for ShareLock on transaction 997; blocked by process 1021. / … CONTEXT: while locking tuple (0,6) in relation "tenants"`.
  - The terminal then closed the card in the same beat: `{"resolved": 0, "returned": 0, "held": [], "closed": 1}` → `('closed_unverified', …)`, one seal.
- **X5 (the terminal as victim; B's `deadlock_timeout` raised to 10s).** The terminal's output, verbatim: `"held": [{"card_id": "4398277e-…", "layer": "seal", "detail": "DeadlockDetected: deadlock detected\nDETAIL:  Process 984 waits for ShareLock on transaction 1097; blocked by process 1059.\n… CONTEXT:  while locking tuple (0,31) in relation \"cards\""}]`.
  - The card stayed `('active','work_done','protect_complete')` with 0 seals. The NEXT beat gave `"closed": 1` and one seal. The worker recovers.
- **X2 (B carries the handoff's real `SET LOCAL lock_timeout = '250ms'`, triage/handoff.py:212).** B: `LockNotAvailable after 0.261s: canceling statement due to lock timeout / CONTEXT: while locking tuple (0,13) in relation "tenants"`. The terminal closed in the same beat.
  - The real performer counts that error as `contention` and moves to the next row (handoff.py:1413–1414, `_CONTENTION` at :800).

**`_mark_beat` against a held close (X3).**
- Control, with no close running: `0.0022s`.
- During a close, another worker's `_mark_beat` waited `0.0869s` and finished `0.0013s` after `commit_action` returned. **It waits out the whole close, the checkpoint walk included.**
- One close held the lock for `0.0857s` from `require_enclosure(terminal_commit)` to `commit_action`'s return. That figure includes a deliberate 0.05 s scheduling sleep in my wrapper, so about 0.036 s net. `_checkpoint_over` alone took `0.0203s`.

**2. Privilege under RLS (role `spine_app`, NOSUPERUSER).**
- Catalog facts:
  - Roles: `[('postgres', True, True, True), ('spine_app', False, False, False)]`, as (rolsuper, rolbypassrls, rolcanlogin).
  - `spine_app` privileges on tenants (SELECT, UPDATE): `(True, True)`.
  - RLS on tenants is enabled and forced: `(True, True)`.
  - Policy: `('tenant_isolation', '*', '(tenant_id = spine.current_tenant())', None)`.
- Raw `SELECT synthetic … FOR SHARE` inside a transaction, as `spine_app`:
  - tenant set → `[(True,)]`
  - tenant unset → `[]`
  - tenant mismatched → `[]`
- The held lock is real. An admin UPDATE under a 500 ms lock_timeout gave `LockNotAvailable: canceling statement due to lock timeout / CONTEXT: while locking tuple (0,1) in relation "tenants"`.
- `require_enclosure` as `spine_app`: select → `None`, commit-in-transaction → `None`. Unset and mismatched contexts raise the guard's `ValueError`, so the empty RLS read is never reached.
- **The whole restore beat ran as `spine_app` (X4):** errors `{}`, terminal `"closed": 1`, the card `closed_unverified` with one seal.
- **Which role production uses.** The worker connects with `SPINE_DATABASE_URL` (worker.py:2417 → `_connect`, autocommit, worker.py:394). Its docstring (worker.py:383–393) says the role shipped today is a superuser, and that RLS binds once the deployment connects as 0116's `spine_app`. infra/migrate.sh:27–31 and infra/README.md:186–187 say the app DSN is the lesser NOBYPASSRLS role, whose name rides inside the secret value (infra/secrets.tf:44). Both roles work.

**3. Refusal paths, driven directly (as superuser, unless marked).**
- Unknown capability: `DeclarationError: no enclosure is declared for 'ride_back.unknown' / 'terminal_select'`.
- Unknown purpose: `DeclarationError: no enclosure is declared for 'ride_back.terminal' / 'terminal_unknown'`.
- `terminal_commit` on an idle autocommit connection: `EnclosureRefused: ride_back.terminal (terminal_commit): transaction_required`.
- `synthetic=false`: `ride_back.terminal (terminal_select): not_fictional` and `… (terminal_commit): not_fictional`. `closable` → `{}`.
- `synthetic` NULL is impossible. 0001:37 declares the column `NOT NULL DEFAULT false`, and the catalog reads `('NO', 'false')`. Driven: `NotNullViolation: null value in column "synthetic" of relation "tenants" violates not-null constraint`.
- No tenants row for the session's own tenant: `not_fictional` for both purposes.
- Tenant context, for `require_enclosure` (both purposes) and for `closable`: unset, malformed and mismatched all raise `ValueError` whose text contains `tenant`. For example `this session has no tenant context (\`app.tenant_id\` unset)…`, `…not a readable tenant id (InvalidTextRepresentation)…`, and `the session's tenant is UUID('1a09…') and this work is for '0000…0001'…`.
- A flip that holds the row first (P3):
  - The flip commits: the terminal waited `0.509s`, then `EnclosureRefused: … not_fictional`.
  - The flip rolls back: `ADMITTED` after `0.508s`.
- The refusal sentence is `'ride_back.terminal (terminal_commit): not_fictional'`. It carries names and a code, no value and no contact.
- **No path admits.**

**4. Honest state on a non-fictional campus (X4, real beat).**
- The terminal reports `{"resolved": 0, "returned": 0, "held": []}`, and the card stays ACTIVE.
- The beat's errors are `{'emergency_handoff': 'HandoffRefused: This handoff unit serves the fictional enclosure only.'}`. The standing worker logs this every beat (`_log_beat`, worker.py:2304–2315). The verbatim line ends `"terminal": {"resolved": 0, "returned": 0, "held": []}, … "errors": {"emergency_handoff": "HandoffRefused: This handoff unit serves the fictional enclosure only."}`.
- `GET /api/console/cards/{id}/holds` shows `"ride_back":[{"state":"lapsed",…,"window_ends_at":"2026-10-10T23:16:57.524580Z"}]`, with no reason for the missing close.
- `GET /api/console/health` carries no field for synthetic state or beat errors: `{"db_reachable":true,"last_beat_at":…,"mind":"unconfigured"}`.
- J-4 reads only that health route and the worker's log; it does not walk a non-fictional campus.
- **Verdict:** the stall is understandable at campus level, through the log line every beat. It is silent at card level and in the terminal's own output. It fails closed: nothing false is written or said, so I file it as Advisory A2.

**5. Witness prose, lines 322–323.** The comment "Owner is paused in Python, with no concurrent SQL" is inaccurate. The poll at 324 (`self._q`, test_verification.py:1385–1388) runs on `self.conn`, which is the beat's own connection (test_verification.py:1464), inside the owner's open transaction.

**The verdict is still sound.** I drove it in P1 M5:
- Inside one poller transaction, poll #1 read `('Client', [])`. Poll #2, after the waiter had blocked, read `('Lock', [1000])`.
- So `wait_event_type` and `pg_blocking_pids` are read live, not from the per-transaction backend-status snapshot.
- A plain SELECT inside the owner's transaction cannot release the owner's FOR SHARE.

A correction record would be append-only and would point back to the line. The accepted bytes need no edit.

**6. Nothing weakened.** Run from the export of W's tip; the witness file's sha256 prefix `32163f196525d504` matches in W and in the export.
- `test_activation_enclosure`: `Ran 8 tests in 50.263s` / `OK`, eight `... ok` lines.
- `test_terminal_organ`: `Ran 28 tests in 24.131s` / `OK`.

## BLOCKING

**None.**

## Advisory

- **A1. The lock order is inverted between the terminal and the handoff performer, and that inversion can deadlock across processes. It is recovered, but only the waits are disclosed.**
  - The terminal takes tenants FOR SHARE, then the card. `_intent` takes the card, then tenants FOR UPDATE (mandate 1 cites the lines).
  - It is reachable only when two processes run the performer and the terminal on the same campus and the same card. worker.py:225–233 says "one campus per process", and I found nothing that enforces it.
  - PostgreSQL resolves the cycle, and both victims were witnessed (X1, X5). With the real 250 ms lock_timeout the performer always yields first (X2) and is counted as `contention`.
  - When the terminal is the victim, the hold is labelled layer `seal` with a deadlock detail. A contention event reads as a seal failure.
  - The `ponytail:` comment (worker.py:1606–1611) names waits but not the deadlock.
  - The order is forced by the accepted E3 barrier, which requires the lock to be held at `commit_action` entry. Asking the enclosure under the card lock instead (inside the payload) would remove the inversion but conflict with E3. That trade is the orchestrator's to weigh.

- **A2. A refusal at selection is silent at card level.**
  - `closable` turns `EnclosureRefused` into `{}` (ride_back.py:510–511), which reads the same as "nothing lapsed". A refusal at commit is named (`held` layer `enclosure`).
  - The smallest honest signal: when the selection's enclosure refuses, the terminal adds one beat-output field, for example `"enclosure": "not_fictional"`, present only when it fires (the shape of `closed` and `recalled`).
    - It reaches the log line, leaves `errors` as E1 requires, and lists no cards on a non-fictional campus.
    - The alternative is `held` entries at selection time, which means running the selection SQL anyway.

- **A3. The lock span widens other writers' windows.**
  - Each close holds the row about 0.036 s net under the fixture (X3), plus any wait for the card lock, because FOR SHARE is taken first.
  - During that span, the operator's `ratify_artifact`/`revoke_artifact` (lock_timeout 250 ms) can get a 503 `temporarily_unavailable` (console_api.py:3530–3537, 3549–3550).
  - Performer claims and permits wait too, and are counted as contention past 250 ms. So are flips and another worker's `_mark_beat`.
  - This is small at the measured span. Re-measure if the openssl walk grows.

- **A4. Witness prose at lines 322–323 is inaccurate; the verdict stands** (mandate 5). It is a candidate for a later dated correction record that points back to the line. The accepted bytes stay unedited.

- **A5. Two refusal paths refuse correctly but with confusing behaviour or text.**
  - In an aborted transaction (`INERROR`), the refusal is the guard's `ValueError` naming `InFailedSqlTransaction` as "not a readable tenant id". It refuses, but the cause is misnamed.
  - On a non-autocommit connection, the guard's own SELECT opens the implicit transaction. So `transaction_required` cannot fire there: the call returns `None` (P1 shows status `0` → `None`). The FOR SHARE then holds until the caller ends the transaction, so the lock claim stays true.
  - The mismatch `ValueError` carries both tenant UUIDs. These are ids, not person-data.

- **A6. W was transiently not clean with `--ignored`, and not by me.**
  - At 04:52:56 IST, `git status --porcelain --ignored` listed 13 `__pycache__/` directories, created 04:49:41–42 IST (`stat`). They included `packages/spine/__pycache__/enclosure.cpython-314.pyc`.
  - By 04:54:41 the same command printed 0 lines.
  - None of my runs could have written them: each set `PYTHONDONTWRITEBYTECODE=1` and imported from my export, which holds 0 `__pycache__`.
  - Container `-4880` was up at the time. I cannot establish whose run it was.

- **A7. Scope note, outside ACT-0's declared capability.** `seal_proof`, `reterminalize`, `reopen_verdict_error` and `resolve_pending_proof` (worker.py:1543–1549, 1612) do not ask the enclosure. ACT-0 declares only `ride_back.terminal` (enclosure.py:38–43). This is noted so that nobody reads the enclosure as covering the whole terminal.

## Could not verify

- Which role the production `SPINE_DATABASE_URL` secret actually names. It is set by the founder's hand (infra/secrets.tf:44). Both roles succeed.
- That the cycle's preconditions arise in real flows. The real performer `_intent` was not driven end to end; I reproduced its lock order in raw SQL on a real fixture card. Whether a card with `contact_attempted` and a lapsed ask at `work_done` arises in real flows is not established. On such a card the close would hold at `guard` after its lock wait.
- Whether two workers per campus is a supported deployment shape.
- Which side PostgreSQL chooses as victim. It depends on timing; I witnessed both outcomes.
- Python 3.12, the CI interpreter. I ran 3.14.3.
- The full suite, the oracle and CI. None was run.
- **Walls:** I opened no walled path, and no search printed a line from one.

SAFE
