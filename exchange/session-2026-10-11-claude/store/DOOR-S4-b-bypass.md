# DOOR-S4-b: third-vantage bypass door over the STORE gate cures (worker 4875)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Not saved to `exchange/session-2026-10-11-claude/store/DOOR-S4-b-bypass.md`.** I did not try. My operating instructions forbid a sub-agent writing report `.md` files, and they also say a door writes nothing in any worktree. This text is the report, for the root to save.

**Subject.** Branch `claude/store-gate-cures-4862`. BEFORE is `d1f0cba2d`, AFTER is `758fb6b9e302bc1832f8048e1553d74af3fcc25c`. The worktree W is clean at AFTER: `git status --porcelain` printed 0 lines, before my work and after it. No migration changed: `git diff --stat d1f0cba2d 758fb6b9e -- db/migrations` printed nothing.

**Method.** I worked from `git archive` exports of `db packages` at both shas, under `scratchpad/4875/{after,before}`. Sabotage happened only in copies of those exports (`4875/cases/`, `4875/lawcases/`). I drove the harness's own `run()`/`psql()`, imported from the export, against my container `spine-intake-test-pg-4875`. Full gates ran by the maker's `run_gate.py` method (`4875/py/gate1.py`). Clock (IST, `date`): 05:23 to 05:40. My container is gone: `docker ps -a | grep -c 4875` printed `0`.

**Two disclosures:**
- My first probe run (`probe0083.out`) is void for the spine_app rows. It skipped the gate's step-4 `ALTER ROLE spine_app LOGIN` (`apply_harness.py:1399–1404`). The re-run `probe0083b.out` replays that act verbatim, and every result below is from the re-run.
- One shell call carried a `cd` into my scratch folder, in a chain. It was harmless (the ledger's E-3 class), but I name it.

## 1 · BEFORE/AFTER: the 0083 block (`apply_harness.py` AFTER 2362–2506)
**Counts.** Both shas carry 21 `psql()` calls in the block (`grep -c "psql("`), and 15 of them are `expect_fail` probes.

| # | AFTER line | operation (table) | role | tenant B→A | expect_fail / named= | status |
|---|---|---|---|---|---|---|
| P1 | 2362 | UPDATE SP (unnamed flip) | postgres | none | yes / "the gravest switch is never anonymous" | unchanged |
| P2 | 2383 | UPDATE SP ×2 (bind: throw, lift) | postgres → **spine_app** | none → **TENANT** | no | **changed** |
| — | 2390 | assert 2 global episodes | postgres | none | assert | unchanged |
| P3 | 2395 | DELETE episodes | postgres | none | yes / "a freeze episode is history" | unchanged |
| P4 | 2399 | same in replica mode | postgres | none | yes / same | unchanged |
| P5 | 2415 | INSERT TSF frozen=false (seat open) | postgres | none → **TENANT** | yes / "this switch is already where you are putting it" | **changed** |
| P6 | 2426 | INSERT TSF frozen=true (arrival) | postgres | none → **TENANT** | no | **changed** |
| — | 2433, 2437 | assert 1 TSF row, 1 campus episode | postgres | none | assert | unchanged |
| P7 | 2447 | UPDATE TSF (no move) | postgres | none | yes / "already there" | unchanged |
| P8 | 2452 | UPDATE SP (no move) | postgres | none | yes / "already there" | unchanged |
| P9–P11 | 2458, 2461, 2465 | TSF DELETE, DELETE in replica mode, TRUNCATE | postgres | none | yes / "an unfreeze is an UPDATE to false" | unchanged |
| P12 | 2471 | TSF re-key | postgres | none | yes / "never a re-key" | unchanged |
| P13–P15 | 2481, 2484, 2488 | SP DELETE, DELETE in replica mode, TRUNCATE | postgres | none | yes / "unfreeze" | unchanged |
| P16a/b | 2493, 2496 | SP re-key, both directions | postgres | none | yes / "never a re-key" | unchanged |
| P17 | 2502 | UPDATE TSF frozen=false (campus lift) | postgres | none → **TENANT** | no | **changed** |

- No `named=` string, no assertion and no `expect_fail` flag changed.
- `psql()` itself (181–202) is outside the diff.

## 2 · BEFORE/AFTER: the laws in `test_migrations.py`
| law | status |
|---|---|
| gapless; L3 records itself; cited-probe-name law; vocabulary widening; tuple checks; L4/L5 fictional seeds | **unchanged** (no hunk) |
| L1 tenant_id (1961–1970) | code unchanged; `GLOBAL_TABLES` **+1**: `activation.global_source_epoch` (:100) |
| L2 ENABLE/FORCE RLS and policy (same test) | unchanged |
| L6 (1623–1656) | code unchanged; **new** `ALLOWED_WEAKENINGS["0129"]` (:190), 29 shapes |
| anchors (1796–1806) | **changed**: ALWAYS 106→126, ENABLE RLS 64→67 |
| tripwire regex `_SELECT_INTO` (:115), `_ANY_CREATE`/`_CREATE` | **unchanged** (`diff -U0` shows them only as hunk context, `-104,0`) |
| tripwire assertion (1615–1621) | **changed**: `assertNotRegex` became `assertEqual(into, PLPGSQL_SELECT_INTO.get(v, []))`; **new** `PLPGSQL_SELECT_INTO["0129"]` (27 targets, :130) |

For every version except 0129 the new assertion is equivalent to the old one: the expected list is `[]`, so the test passes only if there is no match.

**Results:**
- AFTER: `Ran 10 tests in 0.441s` / `OK` (`tm-after.out`).
- BEFORE: `FAILED (failures=4)`, quoted:
  - `AssertionError: 126 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`
  - `Regex matched: 'SELECT x.tenant_id,x.synthetic,x.timezone INTO t'…`
  - `Lists differ: ['CREATE ROLE', 'CREATE ROLE', 'GRANT', 'G[235 chars]ION'] != []`
  - `'tenant_id' not found in '\n    singleton smallint PRIMARY KEY…`

  (`tm-before.out`)

## 3 · The probe bypass hunt (129 migrations, `probe0083b.out`)
**(a) Who refuses each probe.** I read each probe's CONTEXT line at AFTER.

- **P1** → `spine.a_freeze_names_its_human() line 101`, which is 0083:298, the BEFORE seat. The result is identical with TENANT set.
- **P3, P4** → `spine.a_freeze_episode_is_history() line 3`. The episode log carries no hook.
- **P5 at AFTER (TENANT)** → `spine.a_freeze_names_its_human() line 59`, which is 0083:256, the AFTER seat's INSERT raise. So 0129's `activation_freeze_source` fired first in name order and passed, and the refusal is 0083's own.
- **P5 in its BEFORE form (no tenant)** → `activation.invalidate_owned_source() line 17` (0129:517, CONTEXT_INVALID). That is the gate's red.
- **P7, P8** → `a_freeze_names_its_human() line 122` (0083:319, the BEFORE seat).
- **P9–P16** → `spine.a_freeze_is_lifted_not_deleted() line 3`.
- **P7–P16 are the same with or without TENANT** (11 probes, each run both ways). An unset tenant reaching the hook raises CONTEXT_INVALID, so an identical refusal with no tenant means the hook never fired.
- **Trigger order** (`pg_trigger`, name order, all enabled `A`):
  - on `send_policy`: `activation_policy_source/A` first, then `…a_key_is_its_identity/B`, `…bump/B`, `…freeze_is_an_episode/A`, `…freeze_names_its_human/B`, …
  - on `tenant_send_freeze`: `activation_freeze_source/A` first.

**The `named=` check is a substring test over the whole of stderr.** `if expect_fail and named and named not in err` (:198) compares text, not the raising function. I drove it: inside one rolled-back transaction I replaced the hook with a body that raises `'this switch is already where you are putting it (raised by the HOOK)'`, then ran a write that 0083 *admits* (the frozen arrival) as an `expect_fail` probe with that `named=`.
- Result: `HARNESS psql(): PASS`, with `CONTEXT: … activation.invalidate_owned_source() line 1`.
- **The gate's defence is upstream.** On the committed rewrite, `store_hook_failures` returns `D1: activation.invalidate_owned_source() body is not the reviewed 0129 bytes (installed 99 B…)`. Step 1's digest refuses any changed 0129 (case G5a in item 4).
- This property belongs to `psql()`, which these commits did not touch (Advisory A2).

**(b) The named flip as spine_app.**
- **The grant comes from the migrations alone:** `aclexplode` gives `spine_app:INSERT by postgres spine_app:SELECT by postgres spine_app:UPDATE by postgres`, measured before the harness's step-4 re-grant. The step-4 re-grant (`GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine`, :1404) grants it too.
- **A scratch role is refused by the hook:** `scratch_4875` (LOGIN, NOSUPERUSER, NOBYPASSRLS, the same grants, `has_table_privilege` = `t`) with TENANT got `ACT1 refusal | DETAIL: UNAUTHORIZED | … line 13` (0129:513). It got the same refusal via `SET ROLE scratch_4875`.
- **spine_app's results:** with TENANT it landed (`epoch=1`). With no tenant, `line 17 CONTEXT_INVALID`; with `not-a-uuid`, `line 15 CONTEXT_INVALID`.
- **spine_app with a WRONG UUID also landed** (`landed epoch=1`). See A4.
- **The bind lands:** run through the harness's `psql()`, P2 passes. Afterwards I measured `2 epoch=2` (two global episodes, and the global epoch bumped twice).

**(c) The three campus writes under a WRONG tenant** (`…0000000000ee`), as postgres:
- P5: `ACT1 refusal | CONTEXT_INVALID | line 34` (0129:534, the own-row rule). Through the harness that is `✗ EMPTY WITNESS…`, so the probe cannot pass.
- P6: refused at line 34. The harness reports `✗ psql failed`.
- P17: refused at line 34. The harness reports `✗ psql failed`.
- With TENANT, all three pass as the harness writes them. Afterwards the TSF row count is `1,1` (1 TSF row for TENANT, 1 campus episode).

**(d) The hook detached from send_policy.** I did this with a scratch `0130` containing `DROP TRIGGER activation_policy_source ON spine.send_policy`.
- **G3:** `exit=1`, refused by D5: `D5: missing attachments: [('spine.send_policy', 'activation_policy_source', 19261, 'AFTER', 'ROW', ('INSERT', 'DELETE', 'UPDATE'), (1, 2, 3), 'A', 0, False, False)]`.
- **G4:** the same detachment with D5 switched off in the scratch harness gave `exit=0` and `db-apply: GREEN`.
- **So D5's catalogue comparison is the gate's only witness of the hook on send_policy.** The 0083 block passes without the hook (A3).

## 4 · The law bypass hunt (`4875/py/laws.py`; each case runs the named test method on a copy)
**(a) L6:**
- A 30th GRANT → `FAILED`: `Lists differ: [… 'ALTER FUNCTION', 'GRANT'] != [… 'ALTER FUNCTION']`.
- One GRANT removed → `FAILED`.
- ALTER FUNCTION swapped with a GRANT → `FAILED`.
- **Two GRANTs swapped → `OK`.** L6 compares shape words, and two GRANTs have the same shape (A5).
- **The gate on a 30th GRANT:**
  - **G5a**, unrepinned: step 1 refuses with `✗ 0129_notification_activation_store.sql is not the frozen source…`.
  - **G5b**, repinned in scratch: the case added two GRANTs. D3 refuses `('spine_activation_invalidator', 'SELECT', 'activation.campus_control', None)` and names nothing else. The other added grant, `GRANT DELETE ON spine.send_policy TO spine_app`, is outside D3's stated universe ("spine_app outside activation", :498) and is not reported.

**(b) Each of the 29 shapes against a gate check.** I matched them by reading `check_d2_custody` (789–825) and `check_d3_privileges` (828–861), and printed the shapes with `4875/py/weak0129.py`.
- **#2 CREATE ROLE invalidator:** D2's six flags (795–801).
- **#5–#22 relation GRANTs:** `STORE_RELATION_GRANTS` (506–556), compared as an exact closure. All 18 statements map.
- **#23–#26 EXECUTE:** `STORE_EXECUTE_GRANTS` (559–577), exact over `activation`.
- **#27 transient membership:** D2's empty `memberships` (802).
- **#28 transient CREATE:** D3's `creates` (838–841).
- **#29 ALTER FUNCTION OWNER:** D2's owner map and `owned` (805–821).
- **#3 USAGE and #4 EXECUTE on `current_tenant`:** only the invalidator's halves are asserted (835–837, 842). The spine_app and registrar halves sit inside DOOR-S1's verified ceilings.
- **#1 CREATE ROLE registrar: no live check of its flags in the gate.** Its text is frozen by the step-1 digest (A1).

**(c) L1.**
- `GLOBALS` names `activation.global_source_epoch` at `apply_harness.py:71`, at both shas.
- Gate line 130 reads `(81 tables, 16 enumerated globals)`, and `len(GLOBAL_TABLES)` is 16.
- A scratch `0130` containing `CREATE TABLE activation.door4875_untenanted (id bigint PRIMARY KEY)` → `FAILED`: `0130_door4875_scratch.sql: L1 — activation.door4875_untenanted lacks tenant_id and is not an enumerated global`.

**(d) The tripwire.** The regex is unchanged (item 2). 0129 has 27 matches, all 27 inside a dollar-quoted body, against 27 pinned targets. No other migration has a match (`measure.py`).
- A 28th match inside a 0129 body → `FAILED` (`['v_door', 't', …] != ['t', …]`).
- A top-level CTAS in 0129 → `FAILED` (the extra captured token is `'activation'`).
- A CTAS in 0128 → `FAILED` (`['spine'] != []`).

**(e) The anchors.** `measure.py` uses the lint's own expressions over `strip_comments`:
- `ALWAYS stripped 126 raw 133 | ENABLE RLS stripped 67 raw 67`.
- 0129 alone carries 20 ALWAYS and 3 ENABLE RLS.
- One more `ENABLE ALWAYS TRIGGER` in a scratch 0130 → `FAILED`: `127 != 126 : the ENABLE ALWAYS TRIGGER anchor moved…`.
- One more ENABLE RLS → `68 != 67`.

## 5 · Nothing red turned green
- **G1 (AFTER):** `exit=0`, 169 stdout lines, 129 `• applied` lines, last line `db-apply: GREEN — …`. The stdout sha256 begins `94616793a83e2410`, the same as the maker's `gate-c1c.stdout`.
- **G2 (BEFORE):** `exit=1`, 147 lines; stderr is `✗ psql failed (as postgres): … ACT1 refusal / DETAIL: CONTEXT_INVALID / CONTEXT: … line 17`. The sha256 begins `6064938aa9de8550`, the same as the maker's base.
- **The first 147 lines of G1 are byte-identical to G2's 147** (`diff` exit 0, 0 lines). That span covers steps 1–3b, the definer admission line 131, the policies line, and every step up to the 0083 block.
- **No refusal path changed:** the harness diff touches only the 0083 block (four hunks), and the D1–D5 paths I drove still refuse (G3, G5a, G5b, and D1 on the rewritten hook).
- **The 0083 refusals hold:** all 15 `expect_fail` probes refuse with their own 0083 function (item 3a).
- **The 0127 probe** (978–1070, outside the diff) prints line 168 at AFTER. At BEFORE the gate never reached it.
- **The `test_migrations` reds turned green only for the four expected registrations** (item 2), and each one still refuses its sabotage (item 4).

## BLOCKING
**None.**

## Advisory
- **A1. The registrar's CREATE ROLE has no live flag check in the gate.**
  - `check_d2_custody` asserts the six NO-flags for the invalidator only (795–801). Step 4b's precedent ("the re-witness L6 demands for 0015's CREATE ROLE", 1417–1432) asks the live server about both console roles. The ALLOWED_WEAKENINGS comment names D2 accurately ("the invalidator's six role flags").
  - Inside 0129 the risk is closed: the statement's text is frozen by the step-1 digest (G5a).
  - **Drive, G6:** a scratch `0130` with `ALTER ROLE spine_activation_registrar BYPASSRLS;` gives `exit=0` and `db-apply: GREEN`. `ALTER ROLE` is not an L6 spelling for any role (`_WEAKENING`, 1370–1378), and the step that sees role flags (D2) checks only the invalidator. Both facts predate these commits, so I do not count this as a weakening the cures introduced.
  - Recommended cure, for the orchestrator to dispatch: one live assertion of the registrar's flags beside D2's.
  - My packages-wide search for `rolbypassrls` found no registrar-flag check anywhere else, including the product's `_session` (`authority.py:280–286` checks role name and isolation level).
- **A2. `named=` is a text check, not a function check** (:198, unchanged). A drive showed a hook raising 0083's words passes an `expect_fail` probe on a write 0083 admits. D1 and the 0129 digest close this for the hook. Any other later trigger that raised the same words would also pass — the same for every `named=` probe since it existed.
- **A3. The bind probe witnesses 0083, not the hook.** With the hook detached and D5 off, the gate went GREEN (G4). The comment at 2370–2382 describes D6, but the probe asserts nothing about the hook's behaviour (for example, the global epoch moving by 2, or a non-admitted caller refused). The admission line already disclaims "D6 behaviour … the native witness's". If the probe is meant to witness D6, it needs an assertion.
- **A4. For a global change, D6's tenant precondition binds no campus.** spine_app with a WRONG, well-formed UUID threw the global freeze (`landed epoch=1`). This is 0129's design, not one of the two instruments, and it matches the maker's open concern 3 (`M-S4-gate-cures-report.md`).
- **A5. L6 and the tripwire pin shape words and target names, not statements.**
  - Swapping two GRANTs passes L6.
  - A same-shape substitution would pass L6.
  - A table target at the same position with a pinned name passes the tripwire. For a schema-qualified target the captured token is the schema name.
  - The step-1 digest in the gate is the backstop for all three (G5a). `test_migrations` alone does not pin 0129's bytes. The `ponytail:` note at :126–128 discloses the tripwire half.
- **A6. Inside the GRANT shapes, #3 (USAGE) and #4 (EXECUTE on `spine.current_tenant()`) are only half asserted.** D3 checks the invalidator's halves. The spine_app and registrar halves lie inside DOOR-S1's verified ceilings: USAGE confers no object privilege, and EXECUTE outside `activation` is a listed ceiling. The comment's "24 for the finite privilege closure" counts them as closure grants anyway.

## Could not verify
- **Pre-0129 world:** I did not run a 128-migration database. "The same refusal as before 0129" for P5 rests on reading 0083 (:256, the AFTER-seat INSERT raise) and the harness's `named=` claim. I did not observe it.
- **Other test modules:** I ran only `test_migrations` at both shas. The other test modules the maker reports (definer catalogue, support, tenancy, integrity, archmap) I did not re-run.
- **CI:** I did not run Python 3.12 or the six-shard oracle.
- **Product code:** I did not judge `activation/authority.py` or `AUTHORITY-REPIN.md`; they are the ordinary door's.
- **Production:** whether production's `postgres` owns the `activation` schema is not established.

Files are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4875/`:
- `probe0083b.out` (the void first run is `probe0083.out`)
- `gate-G1_after.*`, `gate-G2_before.*`, `gate-G3_detach.*`, `gate-G4_detach_d5off.*`, `gate-G5a_grant_nopin.*`, `gate-G5b_grant_repinned.*`, `gate-G6_registrar_bypassrls.*`
- `tm-after.out`, `tm-before.out`
- `py/` (the scripts: `probe0083.py`, `gate1.py`, `cases.py`, `laws.py`, `measure.py`, `weak0129.py`)

SAFE
