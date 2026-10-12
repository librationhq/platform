# M-S4: STORE gate cures (worker 4862)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

Maker 4862, Opus 5.5. Report only: nothing was pushed or landed. Times come from `date` (IST), 03:45:53 to 04:10:40.

**Bottom line: the database gate is still RED, so `db-apply: GREEN` was never printed.**
- **Cure 1 (F1)** stopped where the brief says to stop, after two commits. The bind probe now holds, but the gate fails at the next 0083 probe.
- **Cure 2 (F3)** is green.
- **Cure 3 (F4)** is green.

**Report file not saved.** I did not write `.../exchange/session-2026-10-11-claude/store/M-S4-gate-cures-report.md`. My operating instructions forbid sub-agents writing report `.md` files, and the harness refuses that write since 2026-09-29. This text is the report, for the root to save.

## Base, worktree, branch
- **Base:** `d1f0cba2d340eb9baf35cf8e18823f66ba49009e`.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862`.
- **Branch:** `claude/store-gate-cures-4862`, tip **`d39328277016632c94c1d8d81634cbe7087b8bca`**. **Not pushed:** `ls-remote` printed 0 lines.
- **Container:** `spine-intake-test-pg-4862`. Nothing was pulled, the image is `sha256:2ba9ca5f…`, and `docker ps -a` is empty at the end.

## Commits, in order
| sha | subject | numstat |
|---|---|---|
| `5503522756f0fb7d4cd101348db474646b41ee0e` | STORE: the 0083 bind probe throws and lifts the global freeze under a campus context (F1, partial) | `db/apply_harness.py` 9 / 1 |
| `861a8117a481e38198fc2712f8b8cd19ed3f2216` | STORE: the authority session check reads the tenant through the one guard (F3) | `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md` 69 / 0; `packages/spine/activation/authority.py` 17 / 4 |
| `7d190948a3a55e3cc64ec413d83f1fd7e83429e6` | STORE: the 0083 named flip is thrown as spine_app, the caller D6 admits (F1 follow-up, partial) | `db/apply_harness.py` 12 / 6 |
| `d39328277016632c94c1d8d81634cbe7087b8bca` | STORE: register 0129 in the migration corpus laws (F4) | `packages/spine/tests/test_migrations.py` 72 / 5 |

Each commit body carries its red and green result lines and ends with the Claude-Session and Co-Authored-By paragraph. Cure 1 has two commits because history is append-only, so I added a follow-up instead of amending.

## Files changed against the base (4), with sha256 at the tip
| file | +/− | lines | sha256 (16 hex) |
|---|---|---|---|
| `db/apply_harness.py` | +15 / −1 | 3443 | `efcc736c7a4e9440` |
| `packages/spine/activation/authority.py` | +17 / −4 | 428 | `c2edd67dc8a5c970` |
| `packages/spine/tests/test_migrations.py` | +72 / −5 | 2035 | `4bfdc0021241e5ed` |
| `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md` | +69 / −0 | 69 | `ac5725c91afee091` |

`py_compile` on the three `.py` files: `compile=0`.

## Cure 1 — the freeze probe (F1): partial, stopped
**Red, reproduced on my container** (03:47:35–03:48:06, `gate-exit=1`). stderr, verbatim:
```
✗ psql failed (as postgres):
SET app.freeze_actor = 'harness';SET app.freeze_reason = 'probe: the bind is real';UPDATE spine.send_policy SET value = '{"frozen": true}' WHERE policy_key = 'global_send_freeze';UPDATE spine.send_pol
psql:<stdin>:1: ERROR:  ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE
```

**Change, after your D6 message.**
- The named throw and lift now pass `psql(..., user="spine_app", tenant=TENANT)`. That sets `app.tenant_id` in the same session, alongside the actor and reason it already set.
- Every assertion the probe makes is kept. No grant, no migration, no hook caller list and no `named=` expectation changed.

**What I measured on 129 migrations** (scratch probes on my container, not committed):
- The activation schema owner is `postgres`, the applier.
- `spine_app` holds UPDATE on `spine.send_policy`: table-level `t`, and column `value` `t`.
- No function writes `spine.send_policy`: a prosrc scan for `UPDATE spine.send_policy` returned no rows.
- The product has no route for the global switch. The `console_api` docstring says the platform switch stays with `set_freeze`. The console's `_conn()` connects as `postgres` with the tenant setting applied.
- I chose `spine_app` because D6 names it and it holds the grant. `postgres` was also admitted. The harness's own D2 note says the applier owns the schema "so it is frozen". My first commit, with `postgres` plus a tenant, passed that probe too.

**The unnamed flip, verified by name.**
- It stays as `postgres`. It is refused by `send_policy_freeze_names_its_human` (BEFORE UPDATE, function `spine.a_freeze_names_its_human()`, "line 101 at RAISE", which is 0083 line 298, the BEFORE-seat raise).
- The refusal is the same with and without `app.tenant_id` (both measured). So 0129's AFTER trigger `activation_policy_source` never fires on it, and `named="the gravest switch is never anonymous"` witnesses what it always did.
- Triggers on `send_policy`, in name order: `activation_policy_source` (AFTER I/D/U), `send_policy_a_key_is_its_identity`, `send_policy_bump`, `send_policy_freeze_is_an_episode` (AFTER), `send_policy_freeze_names_its_human` (BEFORE), `send_policy_freeze_no_delete`, `send_policy_no_truncate`. All are enabled ALWAYS (`A`).

**Gate after the change** (04:00:53–04:01:26, `gate-exit=1`, 147 stdout lines). stderr, verbatim:
```
✗ EMPTY WITNESS: refusal came from something other than 'this switch is already where you are putting it' (as postgres):
psql:<stdin>:1: ERROR:  ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE
```
- **Which probe fails, by code order (not a printed line).** It is the first probe with that `named=`: the rowless campus seated open with an INSERT into `spine.tenant_send_freeze`, as `postgres`, with no tenant.
- So the bind probe, its two-episode count and both DELETE refusals ran and held.
- **Why it fails.** 0129's `activation_freeze_source` runs ahead of 0083's AFTER-seat refusal; same-timing triggers fire in name order. My inference from the names, not run.
- Per the brief I stopped and did not edit the harness further.

**Gate lines** (my captures; stdout byte-identical to 4859's, `6064938a…`):
- 129 `• applied` lines; line 129 is `• applied 0129_notification_activation_store.sql · sha reconciled 93465f2498a9…`.
- Admission line (stdout line 131), verbatim:
```
• definer: admitted exactly one, activation.invalidate_owned_source() RETURNS pg_catalog.trigger, oid 19261, owner spine_activation_invalidator, body sha256 ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8 (5231 B). Q92 R2: D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and D6's catalogue half held at this snapshot. D4's RLS clause is step 3's (ENABLE/FORCE RLS and a policy, held above) and step 3b's policy check (the exact tenant USING/WITH CHECK, next; it refuses the run if it fails). D6 behaviour and the named ceilings are the native witness's: spine_app outside activation; sequences and MAINTAIN; table and sequence defaults; EXECUTE outside activation; roles beyond the four principals. Every other user definer stays refused
```
- Native-values line (stdout line 132), verbatim:
```
  native values to confirm: hook proconfig ['search_path=pg_catalog, pg_temp']; regprocedure activation.bundle_bytes_v1(activation.notice_bundles); CHECK texts ['CHECK ((singleton = 1))', 'CHECK ((epoch >= 0))', 'CHECK (activation_lock_guard)', 'CHECK ((source_epoch >= 0))', 'CHECK ((authority_revision >= 0))', 'CHECK ((octet_length(last_act_digest) = 32))', 'CHECK (activation_lock_guard)', 'CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL)) OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))']; format_type ['activation.global_source_epoch.singleton smallint', 'activation.global_source_epoch.epoch bigint', 'activation.global_source_epoch.activation_lock_guard boolean', 'activation.campus_control.tenant_id uuid', 'activation.campus_control.source_epoch bigint', 'activation.campus_control.authority_revision bigint', 'activation.campus_control.last_act_id uuid', 'activation.campus_control.last_act_digest bytea', 'activation.campus_control.activation_lock_guard boolean']; FK target/enforced/validated [('spine.tenants', True, True), ('activation.notice_acts', True, True)]
```
- **GREEN line: none was printed.**

## Cure 2 — the guard (F3): green
**Change.** `_session()` now calls `assert_session_tenant(cur, tenant_id)` first. The guard's refusal becomes `ActivationRefusal('CONTEXT_INVALID')`. A failure of the guard's own read re-raises the native error it wraps. The role and isolation check keeps its own statement and its CONTEXT_INVALID. A `ponytail:` comment notes there is no `_domain_code` mapping on the re-raise path.

**Behaviour is unchanged.** I compared base and cured `_session` on real PostgreSQL across tenant (unset, '', matching, upper, other, `not-a-uuid`) × role (registrar, postgres) × isolation (read committed, serializable). Result: `cases=24 differing=0`. Four of those cases repeat others, because the fictional TENANT has no hex letters, so `.upper()` changes nothing. A malformed tenant raises `psycopg.errors.InvalidTextRepresentation` in both versions.

**Results:**
- Red: `AssertionError: Lists differ: [] != ['packages/spine/activation/authority.py']` / `… read the tenant context directly instead of calling the one guard` / `Ran 11 tests in 16.851s` / `FAILED (failures=1)`.
- Green on the final bytes: `Ran 11 tests in 16.789s` / `OK`. On the tip: `Ran 11 tests in 17.000s` / `OK`.
- `test_notification_activation_store_support`: `Ran 44 tests in 1.161s` / `OK`.
- `test_suite_integrity` (the rule for any SQL edit): `Ran 6 tests in 36.964s` / `OK`.

**The module's bytes are pinned, so the pin is now stale.**
- Old: 16942 B, `150ba9b0dee1547a…`. New: 17671 B, `c2edd67dc8a5c970…`.
- Where: `native-source.json` (`inputs.authority` and `product_graph`). That file's own digest, 29548 B `c987d227…`, is in turn pinned in the two support files. The old digest also appears in the authority door and handback records, and in 15 exchange records: 60 lines across 19 files at the base.
- **Nothing that runs here catches the stale pin.** The 44 controls do not hash the file on disk. The 56-selector entry that would compare it stops at PRECONDITION; I know that from reading the code, not from a run.
- The proposed refresh is in `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md`: old and new digests, the command, and the steps. No accepted file was edited.

## Cure 3 — the corpus laws (F4): green
**Changes.** Every count was taken with the test module's own regexes over `strip_comments`.
- **Anchors:** ALWAYS 106 → 126 (0129's 20 literal statements), ENABLE RLS 64 → 67. Re-measured in all three places the message names: the assertion, a dated docstring paragraph, and `_WEAKENING`'s note.
- **L6:** `ALLOWED_WEAKENINGS["0129"]` = 2 CREATE ROLE + 26 GRANT (24 closure, 2 transient owner grants) + 1 ALTER FUNCTION, in file order. The authorization comment cites the harness's D2 `check_d2_custody` and D3 `check_d3_privileges`. They are not `named=` probes, so no `named=` string is cited.
- **L1:** `activation.global_source_epoch` joins `GLOBAL_TABLES`. It is a singleton counter that already sits in the harness's GLOBALS; commit b1a492e74 says that line came from the reviewed singleton candidate.
- **Tripwire:** the regex is unchanged. A new `PLPGSQL_SELECT_INTO` enumerates, per migration, the INTO targets of reviewed PL/pgSQL `SELECT … INTO <variable>` statements. For 0129 that is 27, all inside `$$` bodies. Every other migration must have none.
- Sabotage on a scratch copy of the corpus: a SELECT INTO appended to 0128 fails, a 28th appended to 0129 fails, and the unmodified copy passes. A `ponytail:` comment names the ceiling: the targets are pinned, not parsed.

**Results:**
- Red: the four lines in the commit body. The first is `AssertionError: 126 != 106 : the ENABLE ALWAYS TRIGGER anchor moved. …`. Then the tripwire's `Regex matched: 'SELECT x.tenant_id,x.synthetic,x.timezone INTO t' …`, the L6 list `['CREATE ROLE', 'CREATE ROLE', 'GRANT', … 'ALTER FUNCTION']`, and `L1 — activation.global_source_epoch lacks tenant_id and is not an enumerated global`. Totals: `Ran 10 tests in 0.479s` / `FAILED (failures=4)`.
- Green: `Ran 10 tests in 0.467s` / `OK`.
- `test_archmap`: `Ran 13 tests in 5.415s` / `OK`. No regeneration was needed, so there is no map commit.
- `test_suite_integrity`: `Ran 6 tests in 38.744s` / `OK`.
- Definer witness: `Ran 13 tests in 47.322s` / `OK`, printing `native branch: 0129 PRESENT: the exact hook must be admitted natively; container spine-intake-test-pg-4862`, with `NativeGateTest … ok`.

## What the brief asked that I did not do
- **Cure 1 GREEN.** The gate fails at the next 0083 probe; per the brief I stopped and did not edit the harness further.
- **The installed 56-selector entry.** I did not run it: PRECONDITION is not mine to cure, and it writes a private capture outside my scratch.
- **The report file.** Not saved, as stated at the top.
- **Pushing.** Not done. I also opened no PR, did not run the full oracle or `land.sh`, did not use `tools/session.py`, and touched no sealed file.

## Open concerns
1. **Fourteen of the harness's 24 later writes to the six hooked tables are 0083 freeze probes** (read, not run). The other ten are later inserts into the hooked tables. Any of them that run without the campus as context, or as a role other than `spine_app` or the schema owner, will hit 0129's hook. Getting to GREEN needs a new brief.
2. **Global `set_freeze` callers that set no tenant will now be refused** (`CONTEXT_INVALID`). For example `test_console_freeze.py:509` calls it with no campus. I read this; I did not run those modules, so it is not established.
3. **Possible fork for the founder, which I did not decide.** D6 makes a platform-wide freeze require some campus context, and the hook accepts any well-formed UUID for a global change. That sits awkwardly with the "platform hand" convention in the `console_api` docstring.
4. **The new laws need review.** The tripwire enumeration and the GLOBAL_TABLES entry are law changes; a checker should rule on them.
5. **The authority pin needs a reviewed refresh** (AUTHORITY-REPIN.md).

## Revert
To keep history, on the branch: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862" revert --no-edit d1f0cba2d340eb9baf35cf8e18823f66ba49009e..d39328277016632c94c1d8d81634cbe7087b8bca`.

To discard the unit entirely (your call): `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862"`, then `git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/store-gate-cures-4862`.

## Files are in
`/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4862/`
- Gate captures: `gate-red.*`, `gate-c1.*`, `gate-c1b.*`
- Test outputs: `t-*.out`
- Probes and their outputs: `session-equiv.out`, `freeze-probe.out`, `trigger-probe.out`, `measure-0129.out`, `sabotage_tripwire.py`

