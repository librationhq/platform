# DOOR-S1 — the ordinary door over the STORE definer-gate exception 1b8c11db (worker 4849)

*Disclosure by the hand: the door returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. The refusal is recorded first; any re-check is appended after it.*

---

# DOOR-S1: the ordinary door over the STORE definer-gate exception (worker 4849)

*2026-10-11, 02:56 IST (from `date`). Report-only. I built none of this. Read-only on every worktree: the subject worktree still shows `git status --short | wc -l` → `0` and HEAD `1b8c11db23450f86f7e70147a7830ad6f6cb3f26`. No database, container, network, fetch or git mutation. Every Python run used `-I -B` against byte-identical scratch copies, under `.../scratchpad/4849/`.*

**Report file: not saved.** The harness instructions for this run forbid a sub-agent from writing report `.md` files, so I did not try to write `exchange/session-2026-10-11-claude/store/DOOR-S1-definer-gate.md`. To keep it, save this text verbatim.

## Subject and law, re-derived
- **Subject:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843`, branch `claude/store-definer-gate-4843`, HEAD `1b8c11db…`, parent `a2eed0dfb42a3416b5ef437168285d245d555c81`.
  - `shasum -a 256 W/db/apply_harness.py` → `8a160485913109ad837f145a6e7ba10ee56fc2bdc9a718cc38cceb2662502d02`. The same hash for `git show HEAD:db/apply_harness.py`.
  - `wc -lc` → `3273 205262`.
  - Not sealed: main's `tools/session.py` `SEALED` has 12 paths, and `'db/apply_harness.py' in SEALED` → `False`.
- **Law:**
  - Release → `945a60e9…2aa5c20` (5090 B). The Q92 answer is `"selected_option": "first"`, and its scope binding is "all D1–D7 and incorporated proposal/review conditions … no … weakened gates".
  - Packet → `106ecbdc…80e14b` (6588 B).
  - Proposal → `009b5592…62fd1c` (31931 B).
  - Its door → `5fb33475…b5bb9`. Investigation → `e2d04ae4…3d0bb`.
  - Candidate → `39731556…715f8`. Baseline → `53676b23…7a2`, which equals main's harness.
- **0129:** `git show bce53f90…:db/migrations/0129_notification_activation_store.sql` → `679 56040` bytes and lines, sha256 `93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330`. The blob is `5b57dd35…` at both `bce53f90` and `f62e4266` (tree `fa52c0e1…`), which matches the proposal's table.
- **The maker's disclosures, re-derived:**
  - **What it did not do:** no report file, no push, no `test_tenancy_guard` or `test_suite_integrity` run, no D4 table shape, no native run, no witness file. All confirmed.
  - **The three judgment calls:** policy step 1 (the 0129 hash), `control_before_insert` held to D1, and owners frozen to `current_user`. All three are present at the lines cited under item 7.
  - **The ceilings:** `ponytail:` notes at `db/apply_harness.py:222–225` (the D4 shape), `:435–439` (spine_app's spine-side grants, sequences, MAINTAIN) and `:657–658` (the defaults probe covers functions only).
  - **The count:** 65 versus 66. Confirmed under item 8.

## 1 · Base and delta
- `git -C W diff --numstat a2eed0dfb HEAD` → `683	8	db/apply_harness.py`. Exact.
- `diff main.py cand.py` → `68a69` / `>     "activation.global_source_epoch",` (exit 1). The candidate is main plus the singleton line.
- `diff cand.py head.py` → 8 lines `<` and 682 lines `>`. The hunks are:
  - `58a59`: `import json`
  - `200a202,665`: constants, queries, predicates
  - `202a668,669`: `_the`
  - `204a672,843`: the checks
  - `344a984,996`: step 1
  - `493,499c1145,1164` and `502c1167,1168` and `503a1170,1177`: the definer step
- The 8 removed lines are main's `:492–498` and `:501`: the six-line name-only `SELECT n.nspname || '.' || p.proname … WHERE p.prosecdef …` query, its `if definers:`, and the print argument `definers.splitlines())`. Nothing else is removed.
- **AST comparison** of every top-level definition (`ast_cmp.py`):
  - Candidate against HEAD → `changed: ['main']`, `removed: []`, and 35 additions, all new `STORE_*` constants, helpers, `check_*`, `store_hook_*`, `user_definers` and `import json`.
  - Main against HEAD → `changed: ['GLOBALS', 'main']`.
  - Inside `main()`, only the three hunks above differ.

## 2 · The constants (my own parser, `derive.py`, not the maker's)
Verbatim result lines:
```
MATCH    migration sha256 :: 93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330
MATCH    STORE_HOOK_BODY (invalidate_owned_source) :: 5231 B sha256 ef313536…60f8 definer=True $$ opens on line 501 non-ascii=False CR=False
MATCH    STORE_REFUSE_BODY (refuse_mutation) :: 96 B sha256 2c8c938b…f303 definer=False $$ opens on line 226 …
MATCH    STORE_CONTROL_INSERT_BODY (control_before_insert) :: 459 B sha256 ca15093f…c81f definer=False $$ opens on line 229 …
MATCH    STORE_GLOBAL_UPDATE_BODY (global_epoch_before_update) :: 340 B sha256 75ef358d…d2c7 definer=False $$ opens on line 236 …
MATCH    STORE_CONTROL_UPDATE_BODY (control_before_update) :: 1480 B sha256 10d855da…af62 definer=False $$ opens on line 242 …
MATCH    STORE_CONFIG :: ['search_path=pg_catalog, pg_temp']
MATCH    STORE_RELATION_GRANTS rows :: parsed 73 expanded rows, constant 73; sym-diff []
MATCH    STORE_EXECUTE_GRANTS rows :: parsed 18, constant 18; sym-diff []
MATCH    STORE_GUARD_ATTACHMENTS :: parsed 8, constant 8, all ENABLE ALWAYS=True
MATCH    STORE_SOURCE_ATTACHMENTS :: parsed 6, constant 6, all AFTER ROW ENABLE ALWAYS on the hook
```
- The five bodies are cut by D1's rule (the first `$$` after `CREATE FUNCTION activation.<name>`, up to the next `$$`, untrimmed). All are pure ASCII with no carriage returns.
- The grants are parsed from 0129 lines 638–674 only. Line 674's REVOKE leaves the hook's EXECUTE to its owner, so the owner row comes from line 671.
- The proposal's line labels (hook 500–574, etc.) count from the `CREATE FUNCTION` line; the file's comments (501–574, etc.) count from where `$$` opens. Both are consistent.
- The config string assumes PostgreSQL joins list values with `", "` (see item 5).

## 3 · D1–D6 coverage
- **D1:** `check_d1_functions` (`:672–699`).
  - **Checks:** each of the five names has exactly one row anywhere, in `activation`; `kind f`, `nargs 0`, `args ''`, `retset false`, `ret pg_catalog.trigger` (resolved by a join on the type OID), `plpgsql`, the hook a definer and the guards invokers, `config == STORE_CONFIG`; installed `prosrc` bytes equal the gate's literal.
  - **Does not check:** volatility, leakproof, cost or support functions (immaterial), or what the body's references resolve to beyond the incumbent anchor checks at `:1103–1132`.
  - The maker's ceiling ("D6's other properties are behaviour") is accurate.
- **D2:** `check_d2_custody` (`:702–738`).
  - **Checks:**
    - the six NO-flags;
    - no `pg_auth_members` row with the invalidator as role, member or grantor;
    - `pg_shdepend` ownership rows show it owns only the hook;
    - the hook is owned by the invalidator;
    - the schema, both counters and the four guards are owned by `current_user`;
    - none of spine_app, the registrar or the invalidator has MEMBER of any of those owners or of the six source tables' owners, except the invalidator over its own hook.
  - **Does not check:** roles other than those three, or the owner identity of the source tables (only reach).
- **D3:** `check_d3_privileges` (`:741–774`).
  - **Checks:**
    - EXECUTE on the hook, over every non-superuser role plus PUBLIC, equals `[invalidator]`;
    - the invalidator has USAGE on `activation` and `spine`;
    - the invalidator has CREATE on no schema, and none of the four principals has CREATE on `activation`;
    - the invalidator can EXECUTE `spine.current_tenant()`;
    - the exact relation closure (7 privileges, each with and without grant option, at table and column level) for PUBLIC, the registrar and the invalidator over every non-system relation, and for spine_app over `activation`;
    - the exact EXECUTE closure over `activation` functions for all four;
    - a rolled-back default-privilege probe on functions.
  - **Ceilings, verified:**
    - spine_app outside `activation`;
    - sequences;
    - MAINTAIN;
    - table and sequence defaults (the proposal's own D3 says these "remain independently checked");
    - EXECUTE outside `activation` (benign: no user definer survives);
    - roles outside the four, for relations.
- **D4:** `check_d4_guards` (`:814–822`), through `_attachments` (`:787–811`).
  - **Checks:** every non-internal trigger on the two counters, plus guard-function triggers on `spine.tenants`, must equal the 8 expected triggers. The comparison covers relation OID, name, function OID, timing, level, events, UPDATE-OF attribute numbers, `enabled='A'`, `nargs` 0, no WHEN and no constraint trigger.
  - The guard bodies are covered by D1.
  - campus_control's ENABLE and FORCE RLS and its exact tenant USING and WITH CHECK are held by the incumbent step 3 (`:1007–1043`) and step 3b (`:1188–1222`), which sweep every non-system schema.
  - **Not checked anywhere:** the counters' PK, CHECK and FK shape, and the provisioned singleton row. `grep -n -E 'global_source_epoch|campus_control|pg_constraint|contype|pg_get_constraintdef'` on the file finds no constraint or row query. See B1.
- **D5:** `check_d5_sources` (`:825–831`). Exactly six hook attachments anywhere, compared on the same fields. Complete for D5's text.
- **D6:** the catalogue half is covered by D1 (body bytes, the single `search_path` config, no added setting). Behaviour is left to the native witness, and that is disclosed.
- **D7:** review, not code.
- **Admitted only when every condition holds?** No. D4's first sentence is never evaluated (B1). D6 behaviour and the table/sequence defaults are delegated, which is lawful under the proposal's lines 86, 117 and 131.
- **Every other definer refused exactly as before when 0129 is absent?** Yes.
  - The population filter in `user_definers` (`:538–540`) is byte-for-byte main's WHERE clause.
  - The inner joins to `pg_language` and `pg_roles` cannot drop a row (owner and language dependencies).
  - The message text is unchanged.
  - Only the list order (now by OID) and how it is built differ.
- **Inert when 0129 is absent:**
  - `:986–987` `store_file = ROOT / "migrations" / STORE_MIGRATION` / `store = store_file in MIGRATIONS`;
  - `:988` `if store and hashlib.sha256(…` skips step 1;
  - `:1148–1149` `definers, admitted = user_definers(), None` / `if store:` skips the facts and the probe;
  - `:1163` `refused = [d for d in definers if not admitted or d["oid"] != admitted["oid"]]` refuses every definer.
  - Main's tree has 128 migrations and no 0129, so on main this is inert today.

## 4 · The exercise and my probe
- **Maker's exercise:** `python3 -I -B .../4843/exercise.py head.py 0129.sql .../4849/ex` → exit 0, `102 checks, 102 passed, 0 failed`. I ran it with `-I` on purpose, because the maker's directory holds an `inspect.py` that would shadow the standard library.
  - **Counts:** `grep -c '^PASS NEGATIVE'` → `66`, by condition D1 `16`, D2 `13`, D3 `18`, D4 `6`, D5 `13`.
  - **Sabotage:** `check_d1_functions -> []: 11/16 slipped through`; D2 `13/13`; D3 `18/18`; D4 `6/6`; D5 `13/13`.
  - **`main()` drives:** all 10 PASS, for example `MAIN store present, exact hook -> admitted … oid 50001, owner spine_activation_invalidator, body sha256 ef313536…60f8 (5231 B)` and `MAIN store present, 0129 changed by one byte -> refused before apply`.
  - The "malformed facts" detail looks truncated only because its detail string wraps. The next line of output reads `db-apply: ✗ Q92 R2 admission could not be evaluated. This is an error, not a condition result, and it is refused: KeyError('triggers')`.
- **Maker's base checks:**
  - `red_main.py cand.py` → `rc = 1` / `db-apply: ✗ SECURITY DEFINER function(s) in a tenant-scoped schema — these run as their owner and bypass every policy: ['activation.invalidate_owned_source']`.
  - `exercise.py cand.py` → `AttributeError: module 'ah' has no attribute 'STORE_MIGRATION_SHA256'`. Red as claimed.
  - `red_main.py head.py` → a `json.decoder.JSONDecodeError` traceback from `user_definers` (`:528`). Its mock speaks the old text format; this also shows that a non-JSON answer fails closed, but with a traceback.
- **My probe** (`.../4849/probe.py`). The valid catalogue is built from my own parse of 0129's functions, triggers and grants, including spine_app's 0116 spine-side rows that must be ignored. It does not use the harness constants. → `probe: 14 checks, 0 failed`, exit 0. Verbatim:
  - `PASS POSITIVE independent catalogue admitted :: []`
  - `PASS extra argument on the hook -> refused by D1 :: ["D1: activation.invalidate_owned_source() is {… 'nargs': 1, 'args': 'integer' …}, expected {… 'nargs': 0, 'args': '' …}"]`
  - `PASS second overload in activation -> refused by D1 :: ["D1: … must exist exactly once, in activation and nowhere else; found ['activation.invalidate_owned_source()', 'activation.invalidate_owned_source(uuid)']"]`
  - `PASS body differs by one trailing byte -> refused by D1 :: ['D1: … body is not the reviewed 0129 bytes (installed 5232 B, sha256 d7e114f9…a27a)']`
  - `PASS proconfig adds row_security=off -> refused by D1 :: ["D1: … 'config': ['search_path=pg_catalog, pg_temp', 'row_security=off']}, expected {… ['search_path=pg_catalog, pg_temp']}"]`
  - `PASS owner has LOGIN -> refused by D2 :: ["D2: spine_activation_invalidator must be NOLOGIN … it carries ['login']"]`
  - `PASS a pg_auth_members row -> refused by D2 :: ["D2: pg_auth_members rows involve spine_activation_invalidator: ['spine_app IN spine_activation_invalidator']"]`
  - `PASS PUBLIC EXECUTE on the hook -> refused by D3 :: ["D3: EXECUTE on the hook is held by [… 'PUBLIC']; only its owner … may hold it", "D3: unexpected activation EXECUTE: [('public', 'activation.invalidate_owned_source()'), …]"]`
  - `PASS missing source-trigger attachment -> refused by D5 :: ["D5: missing attachments: [('spine.notices', 'activation_notice_source', …)]"]`
  - `PASS hook attached to a seventh table -> refused by D5 :: ["D5: unexpected or altered attachments: [(95555, 'activation_reports_source', …)]"]`
  - `PASS same-name definer in public -> refused by D1 :: ["D1: … found ['activation.invalidate_owned_source()', 'public.invalidate_owned_source()']"]`
  - Through `main()`: `PASS MAIN same-name definer in public :: rc=1 …`, `PASS MAIN independent catalogue admitted :: rc=PASSED-DEFINER-STEP`, `PASS MAIN malformed facts :: rc=1 last=… KeyError('triggers')`.
- **The composition beside 0129 trips none of the stricter rules.** This is a read of the 129 migrations at `bce53f90`, extracted to scratch:
  - The five function names occur only in 0129 (`git grep` outside 0129 → empty).
  - After stripping comments, no GRANT to PUBLIC exists (`grants.py` → `hits 1`, which is only 0116's `GRANT spine_app TO CURRENT_USER`).
  - The only CREATE-on-schema grants are `console` to `spine_console_owner` (0017) and 0129's temporary one.
  - The only event trigger is 0035's `graph_ri_stays_always`. It re-enables graph RI triggers and cannot refuse the probe.
  - 0129 lines 13–14 revoke the global default EXECUTE for the creating role, so the defaults probe comes back `[]`.

## 5 · Static SQL review for PostgreSQL 18 (read, not run)
I captured the three strings the code sends (`capture.py` → 557, 6329 and 350 characters) and read them as sent.
- **Joins and functions.** The mixed comma and JOIN forms bind as intended, because JOIN binds tighter than a comma and every ON clause references only its own join tree. Every `has_*_privilege` call resolves to a `(name, oid, text)` signature (a `regprocedure` argument coerces implicitly to oid, not to text). `jsonb_object_agg` keys are never null. The `pg_shdepend` filter is `refclassid='pg_authid'::regclass AND deptype='o'`. `'pg\_%'` is passed exactly as the incumbent passes it.
- **The maker's five named constructs:**
  - `has_*_privilege('public'::name, …)`: I vouch for this. It is documented that the role name `public` denotes the PUBLIC pseudo-role.
  - `rel.oid::oid::bigint`: I vouch for this. regclass coerces to oid without conversion, and an oid-to-bigint cast exists.
  - `string_to_array(t.tgattr::text,' ')::int[]`: I vouch for this. An explicit cast to text uses the type's output function, which prints space-separated values, and an empty vector gives `{}` and then `[]`.
  - The `regprocedure` text under `SET search_path = pg_catalog`: by my reading of PostgreSQL's procedure formatter it prints `activation.bundle_bytes_v1(activation.notice_bundles)`, qualified, with commas and no spaces. I have not observed it.
  - The normalised `proconfig`: by my reading PostgreSQL stores `search_path=pg_catalog, pg_temp`, joined with `", "`. I have not observed it.
- **Which could refuse a correct composition:** only the last two, if my reading were wrong. A wrong `proconfig` format would refuse all five functions through D1; a wrong `regprocedure` format would refuse through D3's `execute` set. Both fail closed, and both are cheap to observe in the first native run.
- **Error paths.** A missing role makes `has_function_privilege('<missing>'::name, …)` raise an error. That surfaces as "psql failed", so D2's `role … does not exist` branch is unreachable natively. This is harmless.
- **The probe.** It fires 0035's DDL event trigger inside a transaction that is rolled back. By reading this is harmless, which settles the maker's open concern 7.

## 6 · Lean-ness and readability
- **Where the lines go:**
  - the five body literals, `:247–362` (116 lines);
  - the grant and attachment data, `:383–511`;
  - the facts SQL, `:543–665`;
  - the predicates, `:668–839`;
  - the `main()` changes, about 50 lines.
- **Verdict:** the functions are small, coherent and clearly named. For a design that keeps the expected bytes as gate-owned literals, which is the most natural reading of D1, +683 is near the honest minimum.
- **No must-fix bulk.** The concrete advisory cuts are in A4.

## 7 · The three judgment calls
- **(a) Policy step 1, the 0129 hash refused before apply (`:984–995`): lawful.**
  - Step 1 says "The required 0129 file is the frozen migration above".
  - Line 31 says a changed 0129 "must be returned as an exact new policy candidate … cannot be silently rehashed".
  - Step 5 says "For any other source set, the prospective rule is not granted".
  - It is stricter than the incumbent rule only for a definer-free changed 0129, which would breach the contract's SECURITY DEFINER requirement anyway.
- **(b) `control_before_insert`'s body held to D1: lawful.** D4 says "The guard bodies enforce …", and the policy door says "D4's control-before-insert requirement remains part of that closure". A correct composition carries 0129's bytes (MATCH above).
- **(c) Owners frozen to the gate session's `current_user` (`:722–734`): lawful.**
  - D2 says these owners are "identified and frozen … must match the reviewed apply lifecycle".
  - This harness applies every migration and queries the catalogue as the same identity, `psql -U postgres`.
  - Freezing the guards too is stricter than D2's "must not own", and 0129 satisfies it.
- **"No second function of that name anywhere", applied to all five names: stricter than the proposal.** The proposal forbids an overload in `activation` and a same-name *definer* elsewhere, not a same-name invoker elsewhere. No current composition is refused by it. There is a latent over-refusal (A2).

## 8 · "65" against the measured 66
- The commit body (`git log -1 --format=%B`, line 48 of the numbered print) says `- 65 single mutations are each refused by the named condition.`
- The measured count is 66: `grep -c '^PASS NEGATIVE'` → `66`, which is D1 16 + D2 13 + D3 18 + D4 6 + D5 13.
- **How to record the correction:** append-only, as a new commit whose message names `1b8c11db`, quotes its wrong sentence and gives 66 with that split and the command. The cure commit for B1 and B2 is the natural carrier. Never amend or force-push.

## 9 · Disclosure for publication
- `git diff -U0 a2eed0dfb HEAD` was scanned with `scan.py` → `added lines scanned: 683`, `hits: 0`.
- **Classes scanned:** absolute or account paths, account names, credential shapes, coordinates, hold-close names and paths, URLs, and main's `packages/spine/pii.py` EMAIL and PHONE patterns with its fiction allowances.
- **The scanner bites.** Planted lines gave `db/apply_harness.py:10:ABS_PATH`, `:11:EMAIL`, `:14:CREDENTIAL`, `:20:PHONE-SHAPE` and `:21:COORDINATE`, and a `555-01xx` fiction number was correctly exempt.
- Nothing to report by path:line:CLASS. No walled path was opened, and no search printed a walled line.

## BLOCKING

**B1. D4's first sentence is never evaluated, so the hook's OID leaves the refused set in compositions the selected policy forbids.**
- **The law.** D4 (proposal lines 90–94) says: "Require the global table's singleton-key/nonnegative-epoch/immutable-true lock-guard shape and exactly provisioned singleton row; require campus control's keyed tenant/epoch/authority-pointer shape, foreign keys and ENABLE/FORCE RLS with exact tenant USING/WITH CHECK." Policy steps 3–4 (lines 41–42) say: "Require every eligibility condition D1–D7 … Only after all conditions pass may that exact OID be removed". The release binds "all D1–D7 … no … weakened gates".
- **What is covered.** The candidate's facts query (`db/apply_harness.py:553–656`) gathers no `pg_constraint` row and no row of either counter, and a grep of the file confirms no constraint or row query exists. The RLS clause for `activation.campus_control` is held by the incumbent step 3 (`:1007–1043`) and step 3b (`:1188–1222`).
- **What is not covered.** A later migration that drops campus_control's tenant PK or its FKs, drops the counters' CHECKs, or otherwise breaks the singleton's shape is admitted by the definer step. The proposal requires refusal.
- **The disclosure does not cure it.** The maker disclosed this (`:222–225`, "pin pg_get_constraintdef text once a native run has observed it"). That reason does not cover the structural half: PK and FK presence, their columns and targets via `contype`, `conkey`, `confrelid` and `confkey`, and the singleton row via one SELECT. None of that needs predicted text. The candidate already predicts native text in two places (`proconfig`, `regprocedure`) and fails closed there.
- **The narrowing.** The maker's report says its brief narrowed D4. No such brief is on file, and an agent's brief cannot narrow the founder's selected condition.
- **Severity.** The consequence is mistake-class. It does not widen what the hook's pinned body can write. It is still an admission the proposal forbids.
- **Cure (the orchestrator dispatches it):** either
  - add the counter-shape facts and predicates: PK on `singleton`; PK on `tenant_id` with an FK to `spine.tenants`; the deferred FK `(tenant_id,last_act_id)` to `activation.notice_acts`; the CHECKs, by presence or by pinned text failing closed; and exactly one `singleton=1` row; or
  - show, by a named check in the same gate run, that D4's shape is already enforced, or take the narrowing to the founder as a fork.

**B2. The admission line claims more than was checked.**
- `db/apply_harness.py:1172–1177` prints `… Q92 R2 D1–D6 held at this snapshot; every other user definer stays refused`. The commit subject and body say "admit … under D1–D6" and "must pass D1–D6".
- Policy step 6 (line 44) requires reporting "the checked policy basis truthfully", and line 117 forbids claiming that a catalogue query proves D6's behavioural properties. Line 88: "Permissions not queried or exercised cannot be claimed safe".
- What was not checked: D4's shape (B1), D6's behaviour (by design), and D3's sequences, MAINTAIN, spine_app's spine-side grants and the table/sequence defaults (the ceilings).
- This stays false even after B1 is cured, because of D6 and the D3 ceilings. This campaign's errors ledger names this exact class: a true-sounding summary over an unchecked part.
- **Cure:** a one-line rewording that names what was checked (for example, "D1, D2, D3 within its stated universe, D4 attachments, D5, and D6's catalogue half held at this snapshot; D6 behaviour and the named ceilings are the native witness's"), and the same correction recorded in the cure commit.

## Advisory
- **A1. The D3 and D2 ceilings are lawful only while they are disclosed and not claimed (ties to B2).**
  - Outside the closure: spine_app outside `activation` (`:435–436`); sequences and MAINTAIN (`:437–439`); table and sequence defaults (`:657–658`, which the proposal itself delegates); EXECUTE on functions outside `activation`; and roles beyond the four principals for relations and reach (for example `spine_console_owner`, `spine_console_reader`, `spine_graph_owner`, `spine_routing_reader`).
  - The proposal's D3 lists only app, registrar, invalidator and PUBLIC. The reach of other roles is not required, but it should be named in the admission basis.
- **A2. The "only function of that name anywhere" rule (`:680`) refuses any future same-name invoker in another schema.**
  - The proposal would admit that, for example a generic `spine.refuse_mutation()` added for some unrelated table.
  - No current composition is affected (the five names occur only in 0129).
  - The rule also keeps `_attachments`' name-to-OID map (`:792`) unambiguous, so if it is narrowed to `activation`, key that map by OID or by schema-qualified name.
- **A3. The error-class distinction is incomplete.**
  - `store_hook_facts()` (`:1150`) and `user_definers()` (`:1148`) run outside the `try`. A malformed psql answer raises a bare `JSONDecodeError` traceback, which `red_main.py` against HEAD demonstrates; that fails closed (exit 1, container cleaned up by the `finally`), but not with the named "not a condition result" message that policy step 3 asks for.
  - Moving those two calls inside the `try` costs two lines.
- **A4. Lean-ness cuts, none of them must-fix.**
  - (i) The digest element of `STORE_FUNCTIONS` (`:370–381`) and its self-check (`:692–694`) duplicate the `#:` sha256 comments at `:247/323/327/335/342`. Whoever edits a body edits its digest, so the self-check cannot fail where it matters. About 10 lines.
  - (ii) `:731–732`: the chained conditional compares the source relations' owners with themselves. Checking the owner only where an expectation exists reads more directly.
  - (iii) `:539–540` restate `_USER_SCHEMA` (`:514–515`). Keeping it makes the population visibly unchanged; either choice is fine.
  - (iv) `:840–843` has three blank lines between top-level definitions.
  - (v) Optional and larger: cut the bodies at run time from the hash-authenticated 0129 instead of storing 116 literal lines. The trade-off is D1's "gate-owned expected body" and a self-contained review diff, so I do not recommend it over the literals.
- **A5. Commit-body figures to correct in the same append-only correction commit.**
  - "65" → 66 (item 8).
  - "only the eight lines of the old name-only definer query are removed": the eight are six query lines plus `if definers:` and the print-argument line.
  - "must pass D1–D6": see B1 and B2.
- **A6. The first native run should print two values before any verdict is trusted:**
  - the installed `proconfig` of the hook, and
  - one `p.oid::regprocedure::text` for `bundle_bytes_v1`.
  - These are the only two constructs whose formatting I could not vouch for by documentation (item 5).

## Could not verify
- **No PostgreSQL run.** I did not observe any SQL's native behaviour: the five constructs, the actual installed catalogue, the probe's result, or whether the exact composition is admitted natively. Every positive and negative above is against mocked catalogue rows.
- **The maker's brief is not on file.** I cannot check its claimed narrowing of D4, its "commit once" constraint, or its "no second function of that name anywhere" instruction.
- **Whether the oracle already holds D4's shape.** The STORE's native suite has a selector `test_installed_function_trigger_and_constraint_closure` (named in `packages/spine/tests/test_notification_activation_store_support.py:76` at `bce53f90`). I did not establish whether it asserts the counters' PK, FK and CHECK shape and the singleton row, or whether it runs in every gate run on the combined revision. That would bear on the second cure route for B1, but it would not make the definer step's admission conform to policy steps 3–4.
- **"Later contract S1"** (proposal D3) and the admitted contract were not read, so spine_app's exact admitted closure is not established.
- **Not run, per the walls:** `test_tenancy_guard`, `test_suite_integrity`, the oracle, `scripts/land.sh`.
- **The release.** Beyond its hash and its stated relay by the root, I cannot verify that it records the founder's actual selection.

REFUSED


---

*Re-check of the cure fb7acfa0 by the same door, appended by the hand verbatim from its hand-back; the refusal above is recorded first.*

# DOOR-S1 re-check: the cure fb7acfa0 of the STORE definer-gate exception (worker 4849)

*2026-10-11, 03:20 IST (from `date`). Same walls and read-only method as my first report. Subject worktree at the end: `git status --short | wc -l` → `0`, HEAD `fb7acfa01c93c8c52641cf64d280c20089e0a5d9`. Every run used `-I -B` against byte-identical scratch copies in `.../scratchpad/4849/`. Not saved as a file; this text is for appending under my refusal, as asked.*

## Identity and delta
- **The cure commit:**
  - `git -C W rev-parse HEAD HEAD^` → `fb7acfa01c93…` / `1b8c11db2345…`. It is a new commit; nothing was amended.
  - `git diff --numstat 1b8c11db HEAD` → `203	69	db/apply_harness.py`.
  - `git diff --numstat a2eed0dfb HEAD` → `817	8	db/apply_harness.py`.
  - `shasum -a 256` of the file and of `git show HEAD:` → `95f63f74111fca93c2a62714963f4fcdacb937df3ea2384f643d9fded833e4c8`; `wc -lc` → `3407 213097`.
- **What the cure changes** (`ast_cmp.py`, pre-cure against cured):
  - changed: `STORE_FUNCTIONS`, `STORE_GUARD_ATTACHMENTS`, `_attachments`, `_the`, `check_d1_functions`, `check_d2_custody`, `check_d4_guards`, `main`, `store_hook_facts`, `store_hook_failures`;
  - added: `STORE_COUNTER_COLUMNS`, `STORE_COUNTER_CONSTRAINTS`, `check_d4_shape`;
  - removed: none.
- **Against the singleton candidate:** `main` is still the only pre-existing definition that changed. `diff` still shows exactly 8 removed lines, and every hunk at the block boundary is an addition.
- **Inside `main()`**, the cure touches only:
  - the census `try` (`db/apply_harness.py:1273–1281`);
  - the reordered `if store: admitted = …` (`:1287–1288`);
  - the admission line (`:1298–1311`).

## B1: is D4's first sentence now evaluated? Yes.
- **Facts.** The same read-only query now also returns:
  - `constraints` (`:713–722`): `pg_constraint` rows of the two counters with `contype IN ('p','u','f','c','x')`, carrying `conkey`, `confrelid`, `confkey`, `condeferrable`, `condeferred`, `convalidated`, update/delete/match actions, and `pg_get_constraintdef`. PostgreSQL 18's new NOT NULL rows (`contype 'n'`) are excluded, and NOT NULL is compared through `attnotnull`.
  - `columns` (`:723–727`): name, `format_type`, `attnotnull`.
  - `singleton_rows` (`:728–730`).
- **Predicate:** `check_d4_shape` (`:895–936`), called between D3 and the attachments (`:962–965`).
  - **Columns:** the exact set.
  - **Keys and FKs:** structural, by relation OID, sorted `conkey` attribute numbers, `confrelid`, and the paired `(conkey, confkey)` attribute numbers. Deferrable and deferred must match. Validated must be true. Actions must be `aas` (NO ACTION, NO ACTION, MATCH SIMPLE).
  - **CHECKs:** by their `conkey` columns and the pinned non-pretty `pg_get_constraintdef` text, failing closed.
  - **The singleton row:** exactly one row, `(1, epoch >= 0 as an integer, true)`.
- **My derivation from the 0129 bytes** (`derive2.py`, my own parser and deparser). It applies ruleutils' non-pretty rules: OpExpr, NullTest and BoolExpr each parenthesised; Var and Const bare; a `CHECK (…)` wrapper. Verbatim:
  ```
  MATCH    no other ALTER TABLE on the counters in 0129 :: []
  MATCH    STORE_COUNTER_COLUMNS :: 9 columns {…}
  MATCH    STORE_COUNTER_CONSTRAINTS (CHECK text EXACT, not modulo parens) :: parsed 12, constant 12; sym-diff []
     predicted: campus_control CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL)) OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))
     predicted: global_source_epoch CHECK ((singleton = 1))  … (eight in all)
  MATCH    STORE_GUARD_ATTACHMENTS = every 0129 trigger calling a guard + every trigger on a counter :: parsed 10, constant 10; sym-diff []
  ```
  - **Disclosure of my own slip:** my first version sorted the FK's referencing columns while keeping its target columns in declared order. That lost the pairing, and my probe's positive caught it. Corrected, the FK pairing `(tenant_id→tenant_id, last_act_id→act_id)` matches the constant exactly.
  - The earlier constants are unchanged: bodies, config, 73 relation rows, 18 execute rows, 6 source attachments (`derive_v2.py`, all MATCH).
- **Why the predicted CHECK texts are plausible.** No implicit cast appears in any predicted text, because cross-type operators exist (`int24eq`, `int84ge`, `int84eq`). Under the pinned `search_path = pg_catalog`, `octet_length` and the operators print unqualified. Neither point is observed.
- **The RLS clause's delegation is lawful under D4.**
  - Step 3 (`:1131–1167` region, before the definer step) requires ENABLE, FORCE and at least one policy on every non-global table; `activation.campus_control` is not in `GLOBALS`.
  - Step 3b (right after the definer step) requires every policy on such tables, across every non-system schema, to be `tenant_isolation`, `ALL`, with `TENANT_QUAL` as both qual and with_check. That is at least as strict as D4's clause.
  - The OID leaves the refused set before step 3b runs, but nothing acts on that before the run ends, and step 3b's failure refuses the whole run. My probe drives it: `PASS MAIN campus_control USING (true): admitted line printed, then step 3b refuses the run :: rc=1 last=db-apply: ✗ a policy EXISTS but does not isolate by tenant on READ and WRITE …`.
  - The admission line states this ordering itself ("next; it refuses the run if it fails").
- **B1: cured.**

## B2: does the admission line claim only what was checked? Yes.
- `:1301–1311` now reads `Q92 R2: D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and D6's catalogue half held at this snapshot.`
- It then attributes the RLS clause to step 3 and step 3b by name.
- It then says `D6 behaviour and the named ceilings are the native witness's: spine_app outside activation; sequences and MAINTAIN; table and sequence defaults; EXECUTE outside activation; roles beyond the four principals.`
- Those are every ceiling I named in round 1. The last two also gained a `ponytail:` note (`:498–500`).
- My probe asserts every one of those phrases and the absence of "D1–D6 held": `PASS MAIN admission line names the checked basis and every ceiling, no 'D1–D6 held'`.
- One residual docstring says "Every failed D1–D6 condition" (`store_hook_failures`, `:960`). It is internal, not a published claim (A5).
- **B2: cured.**

## The addendum items
- **Ten guard attachments, not eight: right.** I judged this against the bytes and the proposal.
  - **The bytes:** every trigger in 0129 that calls one of the four guards, together with every trigger on a counter, is exactly ten. They are D4's eight (576–599) plus `bundles_insert_only` (line 600) and `acts_insert_only` (line 606), both `refuse_mutation`, `BEFORE UPDATE OR DELETE OR TRUNCATE … FOR EACH STATEMENT`, and enabled ALWAYS at lines 602 and 608 (my parse: `parsed 10 … sym-diff []`).
  - **The proposal:** D4 says "Missing, disabled, substituted or expanded attachments fail". The frozen 0129 itself attaches `refuse_mutation` twice beyond D4's list. The exact set of ten is therefore the only rule that both admits the reviewed migration and refuses any further expansion.
  - `check_d4_guards` (`:939–947`) takes guard OIDs from the `activation` rows only. Mine: `PASS refuse_mutation attached to a third activation table -> refused by D4` and `PASS same-name guard invoker elsewhere attached ON A COUNTER -> refused by D4`.
  - D2 now also holds `notice_bundles` and `notice_acts` to an empty reach. Mine: `PASS spine_app can act as owner of activation.notice_acts -> refused by D2`.
- **First-round A2, narrowed to the proposal's rule:** taken.
  - `:761–763` requires the function exactly once in `activation` and no same-name SECURITY DEFINER anywhere.
  - `_the` picks the `activation` row (`:747–749`), and `_attachments` keys functions by schema-qualified name (`:873`).
  - Mine: `PASS POSITIVE (A2) same-name hook INVOKER in public admitted :: []`.
- **First-round A3: taken.** Both census calls sit inside the `try` (`:1273–1281`). Mine: `PASS MAIN store absent, malformed census (A3) :: rc=1 last=db-apply: ✗ the definer census could not be evaluated. This is an error, not a condition result, and it is ref…`.
- **First-round A4 (i), (ii), (iv): taken.**
  - The digest element and its self-check are gone; the five `#:` sha256 comment lines remain (`grep -c` → `5`).
  - Owners are compared only where an expectation exists (`:807–815`).
  - The block boundary is purely additive.
- **The three corrections, append-only in fb7acfa0's message:** present.
  - Lines 51–54 quote the 65 sentence and give 66 (D1 16, D2 13, D3 18, D4 6, D5 13), with the commands.
  - Lines 55–57 correct the "eight lines" wording.
  - Lines 58–61 correct "under D1–D6" and "must pass D1–D6".

## Re-runs
- **Maker's exercise:** `python3 -I -B .../4843/exercise2.py head2.py 0129.sql .../4849/ex2 head.py` → exit 0, `133 checks, 133 passed, 0 failed`.
  - Constant cross-checks before the positives: `22`.
  - Negatives: `90`, by condition D1 `17`, D2 `13`, D3 `18`, D4 `29`, D5 `13`; `shape: 20`.
  - Sabotage: `check_d1_functions … 13/17`, `check_d2_custody … 13/13`, `check_d3_privileges … 18/18`, `check_d4_shape … 20/20`, `check_d4_guards … 9/9`, `check_d5_sources … 13/13`.
  - `RED-ON-PRE-CURE lines: 22, admitted 22, refused 0`.
  - 12 `main()` compositions pass, including both A3 cases.
- **My probe:** `python3 -I -B probe2.py head2.py 0129.sql .../4849/pr2` → `probe2: 22 checks, 1 failed (plus 1 NOTE)`. The valid catalogue is built from my own parse of 0129, including the counter columns and constraints. Passes, verbatim, refused by D4:
  - `FK to notice_acts NOT ENFORCED (PG18; convalidated false)`
  - `singleton CHECK NOT ENFORCED (text gains NOT ENFORCED)`
  - `FK to spine.tenants gains ON UPDATE CASCADE`
  - `FK to notice_acts becomes MATCH FULL`
  - `deferred FK made DEFERRABLE INITIALLY IMMEDIATE`
  - `global PK replaced by UNIQUE on singleton`
  - `campus PK widened to (tenant_id, source_epoch)`
  - `FK pairing swapped (tenant_id->act_id, last_act_id->tenant_id)`
  - `extra exclusion constraint on campus_control`
  - `epoch retyped to integer`
  - `last_act_digest made NOT NULL`
  - `singleton row with negative epoch`
  - `singleton row epoch as text`

  The two positives also pass.
- **The one FAIL** is `duplicate epoch CHECK -> refused by D4 :: ADMITTED`: a second, identical CHECK under another name collapses into the expected set element (A1).
- **The NOTE** is `NOT ENFORCED FK with convalidated=true … -> ADMITTED` (A2).
- **Disclosure:** `scan.py` → cure `added lines scanned: 203 / hits: 0`; cumulative `added lines scanned: 817 / hits: 0`. The scanner was shown to bite in round 1.

## BLOCKING

**None.**

## Advisory
- **A1. Constraint comparison is a set, so exact duplicates are invisible.**
  - `check_d4_shape` (`:918–929`) compares sets of tuples that leave out `conname`. A second CHECK or FK identical in every compared field (added under another name) is admitted, which my probe shows.
  - The constant's comment (`:450`, "and no others") and the maker's report ("12 constraints and no others") claim more than that.
  - It is semantically inert: an identical CHECK or FK enforces nothing new. That is why this is not blocking.
  - Cure in one line: compare `collections.Counter`s, or also require `len(facts["constraints"]) == len(STORE_COUNTER_CONSTRAINTS)`.
  - The trigger and column sets cannot collapse, because their names are unique per relation.
- **A2. A NOT ENFORCED FK is caught only if PostgreSQL 18 reports it as not validated** (the maker's open concern 2).
  - A NOT ENFORCED CHECK is caught by its text, since `pg_get_constraintdef` appends it.
  - FK text is not compared, so an FK is caught only through `convalidated = false`. I read PostgreSQL 18 as marking NOT ENFORCED constraints NOT VALID, but that is not established.
  - The first native run must print `conenforced` and `convalidated` for both FKs. Or close it now by adding `k.conenforced` to the facts and requiring it true; the column exists on `IMAGE = pgvector/pgvector:pg18`.
- **A3. What the first native run must print before any verdict is trusted:**
  - the hook's `proconfig`;
  - one `p.oid::regprocedure::text`;
  - the eight CHECK constraints' `pg_get_constraintdef` texts, which are 7 distinct texts in five forms (the maker's report says "nine distinct CHECK texts", a count slip that the commit message does not repeat);
  - the nine `format_type` names;
  - `conenforced` and `convalidated` (A2).

  Each mismatch fails closed.
- **A4. A miscount in the cure's commit body.**
  - Line 76 says "the pre-cure harness admits all 22 new D4 cases". There are 23 new D4 negatives: 20 shape plus 3 attachment cases.
  - `exercise2.py` judges 22 of them on the pre-cure file and skips `insert-only refusal on notice_acts dropped`, which the pre-cure file would also admit, by reading its D4 scope.
  - Record the correction append-only in the next commit that touches this.
- **A5. Small items, none of them must-fix:**
  - `store_hook_failures`'s docstring (`:960`) still says "Every failed D1–D6 condition".
  - `check_d4_shape` resolves the FK target `activation.notice_acts` only because it happens to sit in `STORE_GUARD_ATTACHMENTS`. If that coupling is ever broken, the gate refuses (fail-closed) rather than misjudging. Deriving `STORE_RELATIONS` from the FK targets too would make it explicit.
  - Printing the admission line after step 3b instead of before would let "admitted" mean the whole D4 clause held. The current wording is honest either way.

## Could not verify
- **No PostgreSQL run.** I did not observe any of the PostgreSQL 18 output A3 lists.
  - The CHECK texts, the PK, FK and NOT NULL catalogue representation, and how PostgreSQL 18 records NOT ENFORCED (`conenforced` against `convalidated`) are readings of PostgreSQL's rules, not observations.
  - Every positive and negative is against mocked catalogue rows.
- **The witness side is not judged here:** the witness `713d7081`, its update for the six interface changes listed in the maker's report, and the witness maker's "defect 1" report beyond what the cure's text states.
- **Not run, per the walls:** `test_tenancy_guard`, `test_suite_integrity`, the oracle, `scripts/land.sh`.

SAFE
