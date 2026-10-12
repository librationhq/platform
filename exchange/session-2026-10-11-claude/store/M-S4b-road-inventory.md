# M-S4 follow-up: what each road costs (worker 4862, read-only)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

This was read only. I made no edit, ran no gate and started no container. `git status` shows 0 lines and `docker ps` shows nothing. I read the tip `d39328277016632c94c1d8d81634cbe7087b8bca` between 04:10 and 04:19 IST.

**Measured** means taken earlier in this session on my container. **Read** means from the code only, never run.

## Two corrections to my M-S4 report
1. **Open concern 1 overstated the problem.** Of the 24 writes it named, only **3** still fail at the tip. The other 21 never reach 0129's hook: either a BEFORE trigger or a CHECK refuses the row first, or the hook is not attached to that operation (INSERT on `spine.notices` or `spine.tenants`).
2. **Open concern 2 was wrong.** All 10 test calls of the global `set_freeze` path use a class connection that sets `app.tenant_id` for the whole session, as `postgres`:
   - `test_freeze.py:75`
   - `test_console_freeze.py:87`
   - `test_console_posture.py:75`

   They would pass the hook unchanged (read). I had not checked their connections.

## What "the 24" counts
- **Definition:** statements in `db/apply_harness.py` at the tip matching `(INSERT INTO|UPDATE|DELETE FROM) spine.(tenant_send_freeze|send_policy|operators|notices|approval_tokens|tenants)`, at line 2385 or later. That is the 0083 bind probe onward, which is where the gate first failed.
- **Statement lines:** 2385 and 2387 (both from the call at 2383), 2418, 2429, 2449, 2454, 2458, 2462, 2471, 2481, 2485, 2493, 2496, 2505, 2732, 2937, 2946, 2975, 3179, 3185, 3238, 3284, 3289, 3309.
- **Left out by this definition:**
  - The 21 matching statements before line 2385. They all ran with 0129 present and passed in my gate runs (measured).
  - The two 0083 TRUNCATE probes. They are statement-level, and the hook is row-level.
- **`probe_0127_governed_handoff`** (lines 978–1070, the last step before GREEN) writes none of the six tables directly. No migration function other than 0129's own writes them (`git grep` over `db/migrations`). Older migrations write `spine.send_policy` only as top-level seed statements, which ran before the hook existed.
- **Roles in the harness:** `postgres` owns the `activation` schema there (measured). So `postgres` passes the hook's caller check. The base gate run reached `CONTEXT_INVALID`, which comes after the caller check, which proves that.

## The table
Columns:
- **Hook fires?** whether 0129's AFTER hook runs on that statement, and if not, what refuses first.
- **A / B / C:** "OK" means the road admits the statement unchanged; "EDIT" means it must change.

Abbreviations:
- **TSF** = `spine.tenant_send_freeze`
- **SP** = `spine.send_policy`
- **"already there"** = the `named=` string "this switch is already where you are putting it"
- **"unfreeze"** = "an unfreeze is an UPDATE to false"

| # | line (call) | named= | table / operation | role | app.tenant_id | scope | Hook fires? | A | B | C |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2385 (2383) | — (must succeed) | SP UPDATE `value` (throw) | spine_app (base: postgres) | TENANT (base: unset) | global | yes. Base form failed CONTEXT_INVALID; tip form passes (both measured) | OK in either form | OK only as edited (done, 2 commits) | OK in either form (no hook) |
| 2 | 2387 (2383) | — | SP UPDATE `value` (lift) | same as #1 | same as #1 | global | same as #1 | OK | OK as edited | OK |
| 3 | 2418 (2415) | "already there" | TSF INSERT frozen=false (seat open) | postgres | unset | campus | **yes, ahead of 0083's AFTER-seat refusal → CONTEXT_INVALID** (measured: this is the gate's current failure) | **EDIT** | **EDIT** | **EDIT** |
| 4 | 2429 (2426) | — (must succeed) | TSF INSERT frozen=true | postgres | unset | campus | **yes → CONTEXT_INVALID** (read) | **EDIT** | **EDIT** | **EDIT** |
| 5 | 2449 (2447) | "already there" | TSF UPDATE (no move) | postgres | unset | campus | no; 0083's BEFORE seat refuses first | OK | OK | OK |
| 6 | 2454 (2452) | "already there" | SP UPDATE (no move) | postgres | unset | global | no; BEFORE seat | OK | OK | OK |
| 7 | 2458 | "unfreeze" | TSF DELETE | postgres | unset | campus | no; BEFORE `tenant_send_freeze_no_delete` | OK | OK | OK |
| 8 | 2462 (2461) | "unfreeze" | TSF DELETE in replica mode | postgres | unset | campus | no; BEFORE trigger (ALWAYS) | OK | OK | OK |
| 9 | 2471 | "never a re-key" | TSF UPDATE `tenant_id` | postgres | unset | campus | no; BEFORE `…_is_never_rekeyed` | OK | OK | OK |
| 10 | 2481 | "unfreeze" | SP DELETE | postgres | unset | global | no; BEFORE `send_policy_freeze_no_delete` | OK | OK | OK |
| 11 | 2485 (2484) | "unfreeze" | SP DELETE in replica mode | postgres | unset | global | no; BEFORE trigger | OK | OK | OK |
| 12 | 2493 | "never a re-key" | SP UPDATE `policy_key` | postgres | unset | global | no; BEFORE `send_policy_a_key_is_its_identity` | OK | OK | OK |
| 13 | 2496 | "never a re-key" | SP UPDATE `policy_key` (reverse) | postgres | unset | global | no; BEFORE trigger | OK | OK | OK |
| 14 | 2505 (2502) | — (must succeed) | TSF UPDATE frozen=false (campus lift) | postgres | unset | campus | **yes → CONTEXT_INVALID** (read) | **EDIT** | **EDIT** | **EDIT** |
| 15 | 2732 | `expiry_in_flight` | notices INSERT | spine_app | TENANT | campus | no; the hook is not attached to notice INSERT | OK | OK | OK |
| 16 | 2937 (run at 3015) | `tenant_send_freeze_reason_is_visible` | TSF INSERT | postgres | TENANT | campus | no; the CHECK refuses at insert, before AFTER triggers (the tenant context is valid anyway) | OK | OK | OK |
| 17 | 2946 (run at 3015) | `operators_display_name_is_visible` | operators INSERT | postgres | TENANT | campus | no; CHECK first | OK | OK | OK |
| 18 | 2975 (run at 3015) | `notices_instruction_is_visible` | notices INSERT | postgres | TENANT | campus | no; not attached | OK | OK | OK |
| 19 | 3179 | `send_policy_value_is_typed` | SP INSERT | postgres | unset | global | no; CHECK first | OK | OK | OK |
| 20 | 3185 | `send_policy_value_is_typed` | SP INSERT | postgres | unset | global | no; CHECK first | OK | OK | OK |
| 21 | 3238 | — (must succeed) | tenants INSERT | postgres | unset | tenant row | no; the tenants hook fires only on UPDATE OF synthetic, timezone | OK | OK | OK |
| 22 | 3284 | `send_policy_value_is_typed` | SP INSERT | postgres | unset | global | no; CHECK first | OK | OK | OK |
| 23 | 3289 | `send_policy_value_is_typed` | SP INSERT | postgres | unset | global | no; CHECK first | OK | OK | OK |
| 24 | 3309 | `send_policy_value_is_typed` | SP INSERT | postgres | unset | global | no; CHECK first | OK | OK | OK |

**The fix for #3, #4 and #14 is the same on every road:** add `tenant=TENANT`. The rows are for TENANT, so the hook's campus rule is met, and `postgres` is the schema owner (read).

## Product writers of the six tables
**Writers whose context is the open question:**

| writer | path:line | role | app.tenant_id | scope | A | B | C |
|---|---|---|---|---|---|---|---|
| `set_freeze` global path | `packages/spine/notify/freeze.py:82` (UPDATE SP) | the caller's connection | the caller's; `set_freeze` sets none itself | global | OK | OK only if the caller's connection carries some campus | OK |
| `set_freeze` campus path | `freeze.py:102` (TSF upsert) | the caller's | the caller's | campus | needs campus context (all roads) | same | same |
| console connection `_conn()` | `packages/spine/api/console_api.py:351`; sets `app.tenant_id` at `:372` (session-wide) | postgres (per its own docstring) | SPINE_TENANT_ID | — | OK | OK | OK |
| the one live `set_freeze` call | `console_api.py:2394` | via `_conn()` | SPINE_TENANT_ID | campus | OK | OK | OK |

**No live product code throws the global switch.** An AST scan of `packages/` (tests excluded) finds exactly one `set_freeze` call, `console_api.py:2394`, and it passes `tenant_id=` (campus). The `set_freeze(...)` at `api/session.py:107` is a code sample inside the module docstring. The `console_api` docstring at around line 2339 says no route offers the platform switch.

**The other writers fire the hook, but only campus-keyed:**
- `console_api.py:2083`
- `compose.py:860`
- `confession.py:1386`
- `lifecycle.py:241` and `:275`
- `reassess.py:327`
- `send.py:659` and `:1055`
- `token.py:325`

Each needs a campus context and an admitted caller, the same on all three roads. Each has an `assert_session_tenant` earlier in its path, except `send.py:1055`: its enclosing `_activate` has no guard of its own, and I did not trace its callers. The product connects as `postgres`, according to many module docstrings. Whether production's `postgres` owns the `activation` schema depends on who applies the migrations; I did not trace that.

**Writers the hook never fires on:**
- `compose.py:547` (notice INSERT)
- `confession.py:581` (`correction_event_id` is not in the hook's column list)
- `worker.py:1670` (`tenants.last_beat_at` is not in the column list)

## Cost per road
Edit counts are against the base `d1f0cba2`. At my tip, the bind probe is already done Road B's way.

**ROAD A** — 0129 amended so a global change needs no tenant:
- **Harness:** 3 statements must be edited (#3, #4, #14). The bind probe passes in its base form; my 2 commits are optional. That is inferred: `postgres` passed the caller check in the base run.
- **Product call sites to change:** none.
- **`named=` witnesses:** none changes meaning once #3 has a tenant.
- **Price:** 0129 changes, so it becomes a new policy candidate. The 0129 digest `93465f24…` is pinned on 32 lines in 17 files: 3 outside `exchange/` (`db/apply_harness.py`'s STORE_MIGRATION_SHA256, `native-source.json`, the definer witness) and 14 exchange records, including the 8 contrast variants derived from 0129. The hook body digest `ef313536…` is pinned in the harness and the definer witness. The definer review (D7) has to happen again.

**ROAD B** — D6 kept exactly:
- **Harness:** 3 statements must be edited, plus the bind probe, which is done. That is 4 calls (5 statements) against the base.
- **Product call sites to change:** none today. Any future platform-wide caller of `freeze.py:82` must act under some campus context and as an admitted caller.
- **`named=` witnesses:** none changes meaning.
- **Hidden recurring cost (read):** the hook checks the tenant (0129:514–517) **before** it filters by key (0129:520–524). So **every** write to `spine.send_policy`, for **any** key (quiet hours, caps, the page acknowledgement window, and so on), needs a campus context, even though the hook ignores keys other than the freeze and the cap. The ruled-rows-by-migration pattern hits this directly: migrations 0067, 0075, 0076, 0080, 0082, 0091, 0115, 0117, 0118, 0119 and 0120 all wrote `send_policy`. They ran before 0129, so they are unaffected. A future migration of that kind, applied as `postgres` with no tenant, is refused `CONTEXT_INVALID` unless it sets a campus.
- **No re-hash** of 0129.

**ROAD C** — no hook on `spine.send_policy`:
- **Harness:** 3 statements must be edited (#3, #4, #14). The bind probe passes in its base form.
- **Product call sites to change:** none.
- **`named=` witnesses:** none changes meaning.
- **Price:** 0129 changes (drop the attachment, and presumably the branch and the entry in the `TG_RELID` allowed list), so it is a new policy candidate with the same pin cascade as A. The harness's D5 list of attachments (`STORE_SOURCE_ATTACHMENTS`, "exactly the six", line 959) becomes five.
- **Effect on the global epoch (read, not run):** `activation.global_source_epoch` loses its only writer and stays at 0. Global staleness would then rest on `policy_digest`: `source_commitments_v1` hashes the freeze and cap rows' key, value and version, and the reader at around 0129:475–480 compares that digest, then raises STALE_SOURCE, and reads the freeze directly for FROZEN.
- **`send_policy` writes lose 0129's caller restriction.** They keep their grants and 0083's naming.

## What the hook does with the tenant on the global branch (0129, lines 500–576)
- **Line 514:** `v_tenant := spine.current_tenant()`; a value that will not cast raises `CONTEXT_INVALID`.
- **Lines 516–517:** a NULL value raises `CONTEXT_INVALID`.
- **On the `spine.send_policy` branch (lines 520–529), `v_tenant` is never read again.** It is not compared with any row, not written, and not used to choose anything.
- **The only global write** is `UPDATE activation.global_source_epoch SET epoch=epoch+1 WHERE singleton=1` (line 566). It is the same whichever tenant is set.
- **The guard on that table,** `activation.global_epoch_before_update` (lines 235–240), checks only `current_user`, the singleton, the lock guard and epoch+1. It never reads the tenant.
- **That table has no RLS.** 0129 enables RLS only on `campus_control`, `notice_bundles` and `notice_acts`.
- **`spine.current_tenant()` only casts the setting** (the harness pins its body as `nullif(current_setting('app.tenant_id', true), '')::uuid`). So any well-formed UUID passes, including one that names no campus.
- **`v_tenant` is used** only on the campus branch (line 533), the notices fence (line 549) and the campus bump (line 570).

**Conclusion (read, not run):** for global changes, D6's "even for global source changes" is **defensive, not load-bearing**. It is a precondition that some campus be declared. It changes nothing the hook computes or writes, and it binds the act to no particular campus.

## Evidence used
The scratch outputs from M-S4, under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4862/`:
- `gate-c1.stderr`, `gate-c1b.stderr` (the failure at #3)
- `gate-red.stderr` (the base failure)
- `freeze-probe.out` (schema owner, `spine_app` grants, and the named flip landing as postgres + TENANT)
- `trigger-probe.out` (the `send_policy` triggers in name order)

This pass also wrote these working lists to the same folder, all read-only greps:
- `prod-writes-all.txt`
- `mig-writes.txt`
- `pin-0129.txt`
- `pin-0129-files.txt`
- `pin-hookbody.txt`

Everything else above comes from reading the tip.

