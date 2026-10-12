# M-S1 — the STORE definer-gate exception candidate under Q92 R2 (worker 4843)

*Disclosure by the hand: the maker returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 389,544 tokens, 70 tool uses, 1987 s.*

---

# M-S1 maker report: worker 4843, the Q92 R2 definer exception in the database gate

**Report file:** not saved. The harness instructions for this run forbid a sub-agent from writing report files, so this message is the whole report. To keep it, the orchestrator needs to save it verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/store/M-S1-definer-gate-report.md`.

**Headline:** one local commit on `claude/store-definer-gate-4843`, not pushed. The mocked-catalogue exercise passes 102 of 102 checks. No SQL has been run against PostgreSQL. The commit body states one wrong count (65 negative cases; the measured number is 66), described under open concerns.

## Identity
- **Tip built on:** `a2eed0dfb42a3416b5ef437168285d245d555c81`. `git -C ".../Libration AI Platform" rev-parse main` printed exactly that.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843`
- **Branch:** `claude/store-definer-gate-4843`
- **`git rev-parse HEAD`:** `1b8c11db23450f86f7e70147a7830ad6f6cb3f26`. Its parent is `a2eed0dfb…`.
- **Pushed:** nothing (the brief said DO NOT PUSH). No branch sha was pushed.
- **`git diff --numstat a2eed0dfb HEAD`:** `683	8	db/apply_harness.py`
- **Changed file:** `db/apply_harness.py`, 3,273 lines, 205,262 bytes.
  - sha256 (16 hex): `8a160485913109ad`
  - Full: `8a160485913109ad837f145a6e7ba10ee56fc2bdc9a718cc38cceb2662502d02`
  - The file on disk and the committed copy (`git show HEAD:db/apply_harness.py`) have the same hash.
- **Not a sealed file:** `db/apply_harness.py` is not in `tools/session.py` `SEALED`, which lists 12 paths.
- **Base:** main's harness (sha256 `53676b23…`) plus the singleton line equals the candidate `apply_harness.singleton.r1.py.proposed` (sha256 `39731556…`). Against that candidate, my file removes exactly 8 lines (the old name-only definer query) and adds 682.

## What was built (all in `db/apply_harness.py`)
- **Enumeration:** `user_definers()` lists every user SECURITY DEFINER by OID with schema, name, argument types, return type, language, `prosecdef`, `proconfig` and owner. It uses the same population filter as before.
- **Step 1, before apply:** if `0129_notification_activation_store.sql` is in the migration set, its sha256 must equal the frozen value. Otherwise the gate refuses before applying anything.
- **0129 absent:** the exception is inert. Every definer is refused with the old message, which still lists `schema.name` strings.
- **0129 present:** the hook is required.
  - `store_hook_facts()` runs one read-only catalogue query that returns raw rows as JSON. It also runs a probe that creates `activation.q92_default_acl_probe()` inside a transaction, checks its default EXECUTE, and rolls back.
  - One predicate per condition group: `check_d1_functions`, `check_d2_custody`, `check_d3_privileges`, `check_d4_guards`, `check_d5_sources`. D1 runs first because the others depend on the identities it establishes.
  - Only the admitted OID leaves the refused set.
  - A failed condition refuses with the condition named. An exception while evaluating refuses with a separate message ("This is an error, not a condition result"). A SQL error refuses through the existing "psql failed" exit.
- **Output on admission:** the gate prints the admitted OID, `activation.invalidate_owned_source() RETURNS pg_catalog.trigger`, the owner, and the sha256 and length of the installed body.
- **What each condition checks:**
  - **D1** (also covers D6's catalogue-checkable properties): the hook and four guards must each be the only function of that name anywhere, in schema `activation`. Each must be a plain function (`prokind` f) with zero arguments, returning `pg_catalog.trigger` (the type resolved by OID join), not set-returning, in plpgsql. The hook must be SECURITY DEFINER and the guards SECURITY INVOKER. `proconfig` must be exactly `["search_path=pg_catalog, pg_temp"]`, and the `prosrc` bytes must equal the gate's constant exactly.
  - **D2:**
    - The owner role must have all six NO-flags.
    - No `pg_auth_members` row may name it as role, member or grantor.
    - It must own the hook and nothing else (checked via `pg_shdepend` ownership rows).
    - The activation schema, the guards and the two counters must be owned by the applying principal (`current_user`).
    - Through `pg_has_role(...,'MEMBER')`, no runtime role may act as the owner of the hook, the guards, the counters, the schema or the six source tables. The only exception is the invalidator acting as owner of its own hook.
  - **D3:** effective privileges, read from `has_*_privilege` answers (so PUBLIC and role memberships count), never parsed from ACL text.
    - Hook EXECUTE is held only by the invalidator among non-superuser roles, and PUBLIC is checked separately.
    - The invalidator has USAGE on `activation` and `spine`. It holds CREATE on no schema, and no runtime role or PUBLIC holds CREATE on `activation`.
    - The invalidator has EXECUTE on `spine.current_tenant()`.
    - Exact relation-privilege closure, including grant options, across every non-system relation for PUBLIC, the registrar and the invalidator; for `spine_app`, across the `activation` schema only.
    - Exact EXECUTE closure across every `activation` function for all four principals.
    - The defaults probe must come back empty.
  - **D4:** every non-internal trigger on the two counters, plus the `spine.tenants` lock guard, must match the eight expected attachments exactly. Each attachment is compared on relation OID, function OID, timing, level, events, UPDATE OF attribute numbers, ENABLE ALWAYS, `nargs` 0, no WHEN, and not a constraint trigger.
  - **D5:** exactly the six hook attachments, compared on the same fields, with no other attachment of the hook anywhere.

## Constants the gate owns, and how each was derived
- **`STORE_MIGRATION_SHA256`** = `93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330`. I computed it over `git show bce53f9053624b9539aaa270ae3536ec5880a27e:db/migrations/0129_notification_activation_store.sql`: 679 lines, 56,040 B. That path has blob `5b57dd3552b75c954d6e3eadec2b0dadd7f231cd` at both `bce53f90…` and `f62e4266…`.
- **Five body constants.** A script (`gen_bodies.py`) generated the literals from those bytes using D1's rule: take the bytes between the first `$$` after `CREATE FUNCTION <name>` and the next `$$`, markers excluded, nothing trimmed. A second script (`extract.py`) recomputed the hashes, and the exercise compared each constant byte for byte with the migration. The four that appear in the proposal's table match the brief's figures.

  | Function | Bytes | sha256 |
  |---|---|---|
  | `invalidate_owned_source` | 5,231 | `ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8` |
  | `global_epoch_before_update` | 340 | `75ef358d08482c13904f9ea9ca72284627c829deeae643768428deec798bd2c7` |
  | `control_before_update` | 1,480 | `10d855dab82bd2a27b78e9a9a7ac39a6f9f4f25d2a747845f51aa57118cdaf62` |
  | `refuse_mutation` | 96 | `2c8c938b591739da8c477e4b8c34a98c5f86185646e8ff1372ff30e1563df303` |
  | `control_before_insert` (added, see below) | 459 | `ca15093f57f9c31cf1ef55c348ad776a1afb19cde78caba85574cbc6e59bc81f` |

- **`STORE_CONFIG`** = `["search_path=pg_catalog, pg_temp"]`, as the brief states it.
- **`STORE_RELATION_GRANTS`** (73 expanded rows) and **`STORE_EXECUTE_GRANTS`** (18 rows, including the owner's hook) come from 0129 lines 640–666. The exercise found both equal to a regex parse of those GRANT statements, with an empty difference.
- **`STORE_GUARD_ATTACHMENTS`** (8) come from lines 576–599 and **`STORE_SOURCE_ATTACHMENTS`** (6) from lines 618–636. Both equal a parse of the CREATE TRIGGER statements, and every one has its ENABLE ALWAYS line.

## Every command, with its verbatim result line
1. `git -C "/Users/deepankerseth/Work/Libration AI Platform" rev-parse main` → `a2eed0dfb42a3416b5ef437168285d245d555c81`
2. `git -C … worktree add "…/store-definer-gate-4843" -b claude/store-definer-gate-4843 a2eed0dfb…` → `HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`
3. Hashes of the inputs:
   - `shasum -a 256` of the Q92 R2 question → `106ecbdce3a3866f843d18fe189b8eddabd8f2c267a1499a6b3857b5ac80e14b` (6,588 B, matches the brief)
   - The release file → `945a60e91ebdec242893131c98f20285d6b5b038b9f99cfcac49e19aaf2a5c20` (5,090 B; the Q92 entry reads `selected_option: first`)
   - The proposal → `009b55920d9ce2a7285853ca71b370c22d111a6734a5b4a57d4fefd54362fd1c` (31,931 B, matches)
   - The investigation → `e2d04ae4808fce83889a9afd2a077daf95e7c2d54d619d430d965267bef3d0bb`
   - I read the door and `MANIFEST.r1.json` whole.
4. `diff` of main's harness against the candidate → `68a69` / `>     "activation.global_source_epoch",`, exit 1 (the files differ, as expected).
5. `git show bce53f90…:db/migrations/0129…sql` → `exit 0`. `wc` → `679 56040`. `shasum` → `93465f24…09330`.
6. `python3 -I extract.py 0129.sql` → `activation.invalidate_owned_source() 5231 ef313536…60f8 first-line 500`, plus the four guard lines matching the table above.
7. `python3 -c "import pglast"` → `ModuleNotFoundError: No module named 'pglast'`. `which postgres psql` → `postgres not found` / `psql not found`.
8. `python3 -m py_compile db/apply_harness.py` → `py_compile exit: 0` (final bytes).
9. `show_sql.py`, a paren and quote balance check of the generated SQL → `parens balanced: True quotes balanced: True len 6329`, with the same result for the 350-character probe and the 557-character enumeration. This ran before two later edits; neither edit touched SQL.
10. **Red, part 1:** `exercise.py` against the base candidate → exit 1, `AttributeError: module 'ah' has no attribute 'STORE_MIGRATION_SHA256'`.
11. **Red, part 2:** `red_main.py` against the base, whose only definer is the exact hook.
    - First attempt: `rc = PASSED-DEFINER-STEP`, then an IndexError. That was a fault in my script: the sentinel `FROM pg_policies` also matches the step-3 RLS query, so the run stopped before the definer step. I changed the sentinel to `<no rule at all>`, which appears once in the harness.
    - After the fix: `rc = 1` / `db-apply: ✗ SECURITY DEFINER function(s) in a tenant-scoped schema — these run as their owner and bypass every policy: ['activation.invalidate_owned_source']`, exit 1.
12. **Green:** `exercise.py` against the change.
    - First run: `102 checks, 101 passed, 1 failed`. The failure was in my exercise's parser: the 0129 column list wraps a line, giving `instruction, urgency` with a space. I made the parser strip column names; the constant itself was right.
    - Second run: `102 checks, 102 passed, 0 failed`, exit 0.
    - Final run on the committed bytes: `exercise exit: 0`, `102 checks, 102 passed, 0 failed`.
    - The 102 break down as: 20 constant cross-checks, 1 positive, 66 negatives (D1 16, D2 13, D3 18, D4 6, D5 13), 5 sabotage checks, and 10 `main()` composition checks. I counted these with `grep -cE` over `green3.out`.
13. **Sabotage results:** stubbing each predicate to return `[]` let its own negatives through:
    - `check_d1_functions`: 11 of 16 slipped. The other 5 crashed later because the hook's identity was missing.
    - `check_d2_custody`: 13 of 13.
    - `check_d3_privileges`: 18 of 18.
    - `check_d4_guards`: 6 of 6.
    - `check_d5_sources`: 13 of 13.
14. **`main()` composition** (mocked psql and docker), all PASS:
    - 0129 absent, no definer → passes the step.
    - 0129 absent, one other definer → refused with the old message.
    - 0129 absent, the hook alone → refused.
    - 0129 present, exact hook → admitted, with the identity line printed.
    - 0129 present, hook plus another definer → refused.
    - 0129 present, hook absent and no definer at all → refused (D1).
    - 0129 present, same-name definer in `public` → refused (D1).
    - 0129 present, the defaults probe reports a leak → refused (D3).
    - 0129 changed by one byte → refused before any apply.
    - Malformed facts → refused with the error-class message.
15. `git commit -q -F commit-msg.txt` → `commit exit: 0`. `git status --short | wc -l` → `0`.

**The mocked negatives cover everything the brief listed:** correct hook admitted; absent hook with another definer refused; wrong signature; overload; changed body; changed search_path; wrong owner; owner with an elevated flag; a membership row; PUBLIC or app EXECUTE; a missing or extra attachment; a same-name definer in another schema. The exercise script sits in my scratch directory (`.../scratchpad/4843/`) and was not committed.

## What the brief asked that I did not do, and why
- **Report file not saved:** the harness instruction forbids it (see the top).
- **Push and branch sha:** not done; the brief forbids pushing.
- **`test_tenancy_guard` and `test_suite_integrity`: not run.** The walls require them for SQL changes, but the brief limits me to byte-compile and the mocked exercise. I read `test_tenancy_guard.py` without running it: its sweep root is `packages/spine` (lines 172 and 561), so `db/apply_harness.py` is outside it. Whether the oracle wants these runs for this change is for the orchestrator to decide or send out.
- **D4 counter-table shape not checked:** CHECK, PK and FK definitions and the provisioned singleton row. The brief narrowed D4 to guard bodies and attachments, and pinning `pg_get_constraintdef` text would have meant predicting PostgreSQL output I cannot observe. A `ponytail:` comment marks it, with the upgrade path.
- **Native evidence:** none. No database, by brief.
- **Witness file:** not written, by brief.

## Open concerns
1. **No SQL has been executed.** The PG18-specific forms that only a native run can confirm:
   - `string_to_array(t.tgattr::text,' ')::int[]`
   - `rel.oid::oid::bigint`
   - `has_*_privilege('public'::name, …)`
   - The `regprocedure` text format under `SET search_path = pg_catalog`. I expect `activation.bundle_bytes_v1(activation.notice_bundles)`, with commas and no spaces.
   - The normalised `proconfig` string.

   Any mismatch fails closed (a refusal, not an admission). It still needs the native witness.
2. **The D3 closure is exact, which makes it brittle on purpose.** It assumes no PUBLIC grant on any relation; a grep of the migrations found only a comment. If a later migration or the image grants PUBLIC anything on a relation, the STORE composition is refused. The same happens if any of the five function names appears in any schema: I applied the brief's "no second function of that name anywhere" to all five names, which is stricter than the proposal's "in activation" for the guards.
3. **Three judgment calls beyond the brief's list, all disclosed:**
   - I added policy step 1 (the 0129 hash refused before apply), taken from the proposal's steps.
   - I held `control_before_insert`'s body to D1. It is D4's fourth attached guard, and the door had flagged it.
   - D2 freezes the schema, guard and counter owners to the gate session's `current_user`, which is `postgres`, the same identity that applies the migrations.
4. **Ceilings marked with `ponytail:`:**
   - `spine_app`'s spine-side grants, which come from 0116, are not pinned.
   - Sequences and the MAINTAIN privilege are outside the privilege universe.
   - The defaults probe covers functions only.
   - The D4 table shape (above).
5. **Size:** +683/−8. Lines 204–511 are constants and comments (308 lines). Lines 512–843 are the queries and predicates (332 lines, counting the blank lines that separate them from the next function).
6. **The commit body states one wrong figure.** It says "65 single mutations"; the measured count is 66 (D1 16 + D2 13 + D3 18 + D4 6 + D5 13). Fixing it would mean either amending (a history rewrite) or a second commit, and the brief says commit once, so I did neither. The fix is the orchestrator's decision; every other figure in the body matches its source.
7. **The defaults probe fires the 0035 DDL event trigger inside its rolled-back transaction.** I expect no effect, but nothing here has observed it.

## Revert command (append-only)
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843" revert --no-edit 1b8c11db23450f86f7e70147a7830ad6f6cb3f26`

No container was started. The worktree remains for the next step.


---

*Cure report (the same maker, resumed after door 4849's refusal), appended by the hand verbatim from its hand-back.*

# M-S1 cure report: worker 4843, door 4849's B1 and B2, the coordinator's advisories, and witness defect 1

**Report file:** not saved. The harness instructions for this run forbid a sub-agent from writing report files, so this message is the whole report. To keep it, the orchestrator needs to save it verbatim.

**Headline:**
- Both refusal grounds are cured in one new commit, `fb7acfa0`, on top of `1b8c11db`. Nothing was amended or pushed.
- D4's first sentence is now evaluated: the counters' columns, keys, FKs and CHECKs, and the singleton row.
- The admission line now names exactly what was checked and what is left to the native witness.
- 133 of 133 mocked checks pass. On the same catalogues, the pre-cure harness admits all 22 of the new D4 cases.
- **One deliberate deviation from the addendum's wording.** The rule "every trigger calling a guard equals the eight" would refuse the correct 0129, which has ten such triggers, so the exact set is the ten.
- **The witness will need updates.** Several interface changes affect it; they are all listed below.

## Identity
- **Tip:** main `a2eed0dfb42a3416b5ef437168285d245d555c81`.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843`
- **Branch:** `claude/store-definer-gate-4843`
- **Commits, in order:**
  - `1b8c11db23450f86f7e70147a7830ad6f6cb3f26` (parent `a2eed0df`): numstat `683	8	db/apply_harness.py`.
  - `fb7acfa01c93c8c52641cf64d280c20089e0a5d9` (parent `1b8c11db`, this cure): numstat `203	69	db/apply_harness.py`.
  - Cumulative against main: `817	8	db/apply_harness.py`.
- **`git rev-parse HEAD`:** `fb7acfa01c93c8c52641cf64d280c20089e0a5d9`. `git status --short | wc -l` → `0`.
- **Pushed:** nothing.
- **File:** `db/apply_harness.py`, 3,407 lines, 213,097 B.
  - sha256 (16 hex): `95f63f74111fca93`
  - Full: `95f63f74111fca93c2a62714963f4fcdacb937df3ea2384f643d9fded833e4c8`
  - The committed copy (`git show HEAD:db/apply_harness.py`) has the same hash.
- **Against the singleton candidate:** still exactly 8 removed lines, the six name-only query lines, `if definers:`, and `"bypass every policy:", definers.splitlines())`. Everything else is additive.
- **I read the door report whole:** `DOOR-S1-definer-gate.md`, 29,199 B, sha256 `fc0d7c976a72ed0652539526a56d5afe725de82f7e18e1d1d84cd675b9acee10`. I also read the witness report's "Defects found in the harness" section.

## What changed
- **B1, `check_d4_shape(facts)`** is new. It is called between D3 and `check_d4_guards`. All expectations come from 0129 lines 25–40 and 98–100.
  - **`STORE_COUNTER_COLUMNS`**, the exact columns as (name, `format_type`, NOT NULL):
    - global: `singleton smallint NN`, `epoch bigint NN`, `activation_lock_guard boolean NN`.
    - campus: `tenant_id uuid NN`, `source_epoch bigint NN`, `authority_revision bigint NN`, `last_act_id uuid`, `last_act_digest bytea`, `activation_lock_guard boolean NN`.
  - **`STORE_COUNTER_CONSTRAINTS`**, 12 constraints and no others (contype in `p`, `u`, `f`, `c`, `x`):
    - global: PK on `singleton`; CHECK texts `CHECK ((singleton = 1))`, `CHECK ((epoch >= 0))`, `CHECK (activation_lock_guard)`.
    - campus: PK on `tenant_id`; FK `(tenant_id)` → `spine.tenants(tenant_id)`; FK `(tenant_id, last_act_id)` → `activation.notice_acts(tenant_id, act_id)`, DEFERRABLE INITIALLY DEFERRED.
    - campus CHECK texts: `CHECK ((source_epoch >= 0))`, `CHECK ((authority_revision >= 0))`, `CHECK ((octet_length(last_act_digest) = 32))`, `CHECK (activation_lock_guard)`, and the pairing CHECK `CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL)) OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))`.
  - **PKs and FKs** are compared structurally through `pg_constraint`, by OID and attribute number (`conkey`, `confrelid`, and paired `conkey`/`confkey`), together with deferrable, deferred, validated, NO ACTION and MATCH SIMPLE (`confupdtype`, `confdeltype`, `confmatchtype` = `aas`).
  - **CHECKs** are compared by their `conkey` columns plus their pinned `pg_get_constraintdef` text (non-pretty). The text is predicted, fails closed, and is marked with a `ponytail:` comment as a value the first native run must print and confirm.
  - **The singleton row:** exactly one row, `(1, epoch >= 0, true)`.
  - **The RLS clause** is not re-checked. Step 3 (ENABLE/FORCE and a policy) runs before the definer step, and step 3b's policy check (the exact `TENANT_QUAL` on read and write) runs right after it. The block comment and the admission line both say so by name, including that 3b runs next and refuses the run if it fails.
  - **New facts** from the same query: `constraints`, `columns` and `singleton_rows`.
- **Witness defect 1:** `check_d4_guards` now takes every trigger anywhere whose function is one of the four guard OIDs, plus every trigger on the counters, and requires that set to equal `STORE_GUARD_ATTACHMENTS` exactly.
  - **Deviation from the addendum's literal wording:** 0129 has ten guard-calling triggers. Besides D4's eight, it attaches `refuse_mutation` as `bundles_insert_only` (line 600) and `acts_insert_only` (line 606), both enabled ALWAYS at lines 602 and 608.
  - Requiring "the eight" would refuse the correct migration, so I added those two rows from the migration bytes, and the exact set is ten.
  - Both of the witness maker's probes are now refused.
- **B2, the admission line**, verbatim from the mocked run:

  > `• definer: admitted exactly one, activation.invalidate_owned_source() RETURNS pg_catalog.trigger, oid 50001, owner spine_activation_invalidator, body sha256 ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8 (5231 B). Q92 R2: D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and D6's catalogue half held at this snapshot. D4's RLS clause is step 3's (ENABLE/FORCE RLS and a policy, held above) and step 3b's policy check (the exact tenant USING/WITH CHECK, next; it refuses the run if it fails). D6 behaviour and the named ceilings are the native witness's: spine_app outside activation; sequences and MAINTAIN; table and sequence defaults; EXECUTE outside activation; roles beyond the four principals. Every other user definer stays refused`

  A new `ponytail:` comment names the last two ceilings (EXECUTE outside `activation`, and roles beyond the four principals).
- **A2:** D1 now requires each of the five functions exactly once in `activation`, with no same-name SECURITY DEFINER anywhere. A same-name invoker elsewhere is admitted. `_the` picks the `activation` row, `_attachments` keys functions by schema-qualified name, and `check_d4_guards` takes guard OIDs from the `activation` rows only.
- **A3:** `user_definers()` and `store_hook_facts()` now run inside the try. A malformed answer prints `db-apply: ✗ the definer census could not be evaluated. This is an error, not a condition result, and it is refused: …`.
- **A4:**
  - (i) The duplicated digest element and its self-check are gone; `STORE_FUNCTIONS` values are now `(definer, body)`.
  - (ii) Owners are compared only where an expectation exists.
  - (iv) The block now sits after main's four existing blank lines and is followed by two, so that boundary of the diff is purely additive.
  - (v) left as is.
- **Corrections to 1b8c11db**, made append-only in fb7acfa0's message:
  - It quotes "- 65 single mutations are each refused by the named condition." and gives 66 (D1 16, D2 13, D3 18, D4 6, D5 13), with the commands `grep -c '^PASS NEGATIVE'` and `grep -cE '^PASS NEGATIVE refused by D<n>'`.
  - It corrects "only the eight lines of the old name-only definer query are removed" to the six query lines plus `if definers:` and the print-argument line.
  - It corrects the "under D1–D6" subject and the "REQUIRED and must pass D1–D6" sentence to the B2 basis.

## Interface changes the witness (713d7081) must follow
1. **`STORE_FUNCTIONS`** values change from `(definer, body, sha256)` to `(definer, body)`. The witness unpacks three at its lines 163 and 415–417. Running the original exercise against the cured file fails the same way: `ValueError: not enough values to unpack (expected 3, got 2)`.
2. **`STORE_GUARD_ATTACHMENTS`** grows from 8 to 10 rows:
   - The two new rows are `("activation.notice_bundles", "bundles_insert_only", "refuse_mutation", "BEFORE", "STATEMENT", ("DELETE","UPDATE","TRUNCATE"), ())` and the same with `activation.notice_acts` / `acts_insert_only`.
   - So `STORE_RELATIONS` gains `activation.notice_bundles` and `activation.notice_acts`, and D2 custody now covers them (owner unconstrained, `reach` must be empty).
   - The witness's pinned counts and digests for these sets (`DERIVED_SETS`) will change.
3. **New public names:**
   - `check_d4_shape(facts) -> list[str]`, `STORE_COUNTER_COLUMNS` and `STORE_COUNTER_CONSTRAINTS`.
   - `store_hook_failures` now calls `check_d4_shape`.
   - New facts keys are required:
     - `constraints`: a list of `{rel, type, key, frel, fkey, deferrable, deferred, validated, actions, def}`.
     - `columns`: a list of `[rel, name, type, notnull]`.
     - `singleton_rows`: a list of `[singleton, epoch, lock_guard]`.
   - `rels` must hold `activation.notice_acts`, with columns `tenant_id` and `act_id`, plus every counter column.
4. **D1 semantics:** a same-name invoker outside `activation` is now admitted. The message is now `D1: activation.<f>() must exist exactly once in activation, with no same-name SECURITY DEFINER anywhere; found …`. The witness's asserted substring `…() must exist exactly once` still matches.
5. **Error text:** "Q92 R2 admission could not be evaluated." became "the definer census could not be evaluated." The phrase "not a condition result" is kept.
6. **Admission line:** the witness's asserted prefix, up to `(5231 B)`, is unchanged.

**Unchanged names and signatures:**
- `STORE_MIGRATION`, `STORE_MIGRATION_SHA256`, `STORE_HOOK`, `STORE_INVALIDATOR`, `STORE_REGISTRAR`, `STORE_CONFIG`, `STORE_COUNTERS`.
- `STORE_SOURCE_ATTACHMENTS`, `STORE_RELATION_GRANTS`, `STORE_EXECUTE_GRANTS`, and the five `STORE_*_BODY` constants.
- `check_d1_functions` through `check_d5_sources`, `store_hook_failures`, `store_hook_facts`, `user_definers`, `_tgtype`.

## Every check, with its verbatim result
1. `python3 -m py_compile db/apply_harness.py` → `py_compile exit: 0` (final bytes).
2. SQL balance via `show_sql.py` → `parens balanced: True quotes balanced: True len 7471`, with the same for 350 and 557.
3. `exercise2.py` (scratch, not committed) on the final file, with the pre-cure harness as the fourth argument → `exercise2 (with pre-cure red) exit: 0`, `133 checks, 133 passed, 0 failed`. The 133 break down as follows (counted with `grep -cE` over `cure2.out`):
   - **22 constant cross-checks against a mechanical parse of 0129.** Among them: `PASS D4 attachments == 0129 CREATE TRIGGERs calling a guard anywhere + on the counters :: 10 triggers`, `PASS D4 columns == 0129 CREATE TABLE columns (name, type, NOT NULL)`, `PASS D4 constraints == 0129 keys, FKs and CHECKs (CHECK text equal modulo parentheses and spaces) :: 12 constraints; diff []`, the five bodies, the five `#:` digest lines, `D3 relation grants … 73 rows; diff []`, `D3 EXECUTE grants … 18 rows; diff []`, and `D5 … 6 triggers`.
   - **3 positives:** the exact hook is admitted; `POSITIVE (A2): a same-name INVOKER of the hook in another schema is admitted :: []`; `POSITIVE (A2): a same-name guard INVOKER elsewhere, attached on spine.tenants, is admitted (keyed by schema and OID) :: []`.
   - **90 negatives**, each refused by its named condition: D1 17, D2 13, D3 18, D4 29 (20 of them shape), D5 13.
   - **The new D4 negatives** (each result line is `PASS NEGATIVE refused by D4: …`):
     - `global_epoch_before_update attached to spine.notices`
     - `control_before_update attached to notice_bundles`
     - `insert-only refusal on notice_acts dropped`
     - `shape: global PK dropped` and `shape: campus_control PK dropped`
     - `shape: FK to spine.tenants dropped` and `shape: deferred FK to notice_acts dropped`
     - `shape: FK target changed to notice_bundles` and `shape: FK target column changed`
     - `shape: deferred FK made immediate` and `shape: FK gains ON DELETE CASCADE`
     - `shape: nonnegative-epoch CHECK missing` and `shape: singleton-key CHECK text changed`
     - `shape: lock-guard CHECK NOT VALID` and `shape: pointer-pairing CHECK missing`
     - `shape: extra UNIQUE on a counter`
     - `shape: zero singleton rows`, `shape: two singleton rows`, `shape: wrong singleton key` and `shape: singleton lock guard false`
     - `shape: epoch column retyped`, `shape: source_epoch made nullable` and `shape: extra column on campus_control`
   - **New D1 negatives:** `guard overload in activation` and `same-name DEFINER of a guard in another schema`.
   - **6 sabotage stubs:** `check_d1_functions -> []: 13/17 slipped through` (the rest crash on the missing identity), `check_d2_custody 13/13`, `check_d3_privileges 18/18`, `check_d4_shape 20/20`, `check_d4_guards 9/9`, `check_d5_sources 13/13`.
   - **12 `main()` compositions:** the 10 from before (with the admission check now asserting the B2 wording, every ceiling and the absence of "D1–D6 held"), plus `PASS MAIN store absent, malformed definer census -> refused as an ERROR, distinctly (A3) :: … JSONDeco…` and `PASS MAIN store present, malformed facts answer -> refused as an ERROR, distinctly (A3) :: … JSONDecodeError('Expecting property name en…`.
4. **Red against the pre-cure harness (1b8c11db, file sha `8a160485913109ad`)** on the same catalogues: 22 lines of `RED-ON-PRE-CURE ADMITTED: …`. That is all 20 shape mutations plus `global_epoch_before_update attached to spine.notices` and `control_before_update attached to notice_bundles`.
5. **Base reds, re-run:**
   - `exercise.py` on the base candidate → exit 1, `AttributeError: module 'ah' has no attribute 'STORE_MIGRATION_SHA256'`.
   - `red_main.py` on the base → `rc = 1` / `db-apply: ✗ SECURITY DEFINER function(s) in a tenant-scoped schema — these run as their owner and bypass every policy: ['activation.invalidate_owned_source']`, exit 1.
6. **The original `exercise.py` on the cured file** → exit 1, `ValueError: not enough values to unpack (expected 3, got 2)`. That is interface change 1; `exercise2.py` supersedes it.
7. `git commit -q -F commit-msg-cure.txt` → `commit exit: 0`. The trailers `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: …` are contiguous at the end.

## Not done, and why
- **Report file:** not saved (harness rule).
- **Push:** not done.
- **`test_tenancy_guard` and `test_suite_integrity`:** not run. The brief allows only byte-compile and the mocked exercise. The guard sweeps `packages/spine`.
- **Database:** none, by brief.
- **PK and FK definition text** (as opposed to CHECK text) is not pinned. It is compared structurally, as the brief directs.

## Open concerns
1. **No SQL has been executed.** The first native run should print and confirm, before any verdict is trusted:
   - the hook's `proconfig`;
   - one `regprocedure` text;
   - the nine distinct CHECK texts (five forms);
   - the `format_type` names, though built-in names are low-risk.

   Any mismatch fails closed.
2. **PG18 `NOT ENFORCED` constraints:** I rely on such a constraint showing `convalidated = false` and/or extra `NOT ENFORCED` text. That is my reading and is not established.
3. **Admission timing:** the admission line is printed before step 3b's policy check runs. The line says so, and 3b still refuses the whole run if it fails.
4. **The ten-not-eight deviation** above is my reading of the migration bytes against the addendum's wording. The orchestrator may judge it.

## Revert (append-only)
- Cure only: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843" revert --no-edit fb7acfa01c93c8c52641cf64d280c20089e0a5d9`
- Both commits: add `1b8c11db23450f86f7e70147a7830ad6f6cb3f26` after it in the same command.

No container was started. The scratch scripts are under `.../scratchpad/4843/`, uncommitted.


---

*Follow-up report (the same maker, after door 4849's re-check advisories), appended by the hand verbatim from its hand-back.*

# M-S1 follow-up report: worker 4843, door 4849's re-check advisories A1–A5

**Report file:** not saved. The harness instructions for this run forbid a sub-agent from writing report files, so this message is the whole report.

**Headline:** one more commit, `85b4e71b`, on top of `fb7acfa0`. Nothing was amended or pushed. All five advisories are taken:
- **A1:** duplicate constraints are now counted, not collapsed.
- **A2:** `conenforced` is now required for every PK, FK and CHECK.
- **A3:** the predicted native values are printed on admission.
- **A4:** the fb7acfa0 miscount is corrected in this commit's message.
- **A5:** the docstring is truthful, and FK targets are derived explicitly into `STORE_RELATIONS`.

136 of 136 mocked checks pass. Against fb7acfa0's harness, the same exercise fails exactly the three new checks.

## Identity
- **Tip:** main `a2eed0dfb42a3416b5ef437168285d245d555c81`.
- **Worktree and branch:** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843`, `claude/store-definer-gate-4843`.
- **Commits and numstats:**

  | Commit | Parent | numstat |
  |---|---|---|
  | `1b8c11db23450f86f7e70147a7830ad6f6cb3f26` | `a2eed0df` | `683	8	db/apply_harness.py` |
  | `fb7acfa01c93c8c52641cf64d280c20089e0a5d9` | `1b8c11db` | `203	69	db/apply_harness.py` |
  | `85b4e71b0fa1f20471e5453a64813463b5f6883d` (this follow-up) | `fb7acfa0` | `44	22	db/apply_harness.py` |
  | Cumulative against main | | `839	8	db/apply_harness.py` |

- **`git rev-parse HEAD`:** `85b4e71b0fa1f20471e5453a64813463b5f6883d`. `git status --short | wc -l` → `0`.
- **Pushed:** nothing.
- **File:** `db/apply_harness.py`, 3,429 lines, 214,558 B.
  - sha256 (16 hex): `2b85d057c7fd01f2`
  - Full: `2b85d057c7fd01f2f4c5b7a1c15e266679f42f675bb92cb3bdf44e0e7b821457`
  - The committed copy (`git show HEAD:`) has the same hash.
- **Against the singleton candidate:** still exactly 8 removed lines.
- **The door file** at read time: 43,761 B, sha256 `233744a279299caa…`. I read the appended re-check whole.

## What changed
- **A1:** `check_d4_shape` now compares `collections.Counter` multisets of the constraint tuples, so a second identical constraint under another name is refused. `import collections` is added at the top. The constant's comment now says duplicates are counted.
- **A2:** the constraints facts gain `'enforced', k.conenforced`, and every expected tuple requires `enforced = True`. On a pre-18 server the column is missing, so the query errors, which is a refusal; `IMAGE` is pg18.
- **A3:** after the admission line, the gate prints one more line. The fail-closed comparisons are unchanged; on a mismatch, the refusal messages already carry the observed tuples. From the mocked run:

  > `  native values to confirm: hook proconfig ['search_path=pg_catalog, pg_temp']; regprocedure activation.bundle_bytes_v1(activation.notice_bundles); CHECK texts ['CHECK ((singleton = 1))', 'CHECK ((epoch >= 0))', 'CHECK (activation_lock_guard)', 'CHECK ((source_epoch >= 0))', 'CHECK ((authority_revision >= 0))', 'CHECK ((octet_length(last_act_digest) = 32))', 'CHECK (activation_lock_guard)', 'CHECK ((((authority_revision = 0) AND …))))']; format_type [the nine 'relation.column type' entries]; FK target/enforced/validated [('spine.tenants', True, True), ('activation.notice_acts', True, True)]`

  The `ponytail:` comment now lists exactly these values.
- **A5:**
  - The `store_hook_failures` docstring now names the checked basis the admission line names.
  - `STORE_RELATIONS` is now defined after `STORE_COUNTER_CONSTRAINTS` and adds the FK targets explicitly. Its value is unchanged, same order: `('spine.tenants', 'spine.operators', 'spine.notices', 'spine.approval_tokens', 'spine.tenant_send_freeze', 'spine.send_policy', 'activation.global_source_epoch', 'activation.campus_control', 'activation.notice_bundles', 'activation.notice_acts')`.
- **A4, the correction recorded in 85b4e71b's message:**
  - It quotes fb7acfa0's "On the same catalogues, the pre-cure harness admits all 22 new D4 cases." (line 76 of that message).
  - It gives 23 new D4 negatives (20 shape plus 3 attachment), of which exercise2 judged 22, skipping "insert-only refusal on notice_acts dropped".
  - It reports that `exercise3.py` judges all 23, plus this commit's 2, against the 1b8c11db harness: `grep -c '^RED-ON-PRE-CURE ADMITTED'` → 25 and `grep -c '^RED-ON-PRE-CURE refused'` → 0.
- **A correction to my previous report only** (not in any commit message): I wrote "the nine distinct CHECK texts (five forms)". The truth is eight CHECK constraints with seven distinct texts.

## Interface changes for the witness maker (4850), against fb7acfa0
1. **`facts["constraints"]` rows need a new boolean key `enforced`** (from `pg_constraint.conenforced`), true for every expected PK, FK and CHECK. `check_d4_shape` raises `KeyError('enforced')` on a row without it. In `main()` that becomes the error-class refusal.
2. **`check_d4_shape` counts duplicates.** A fixture that lists a constraint twice is now refused, where before it was admitted.
3. **One new output line** after the admission line, beginning `  native values to confirm:`. The admission line itself is byte-for-byte as in fb7acfa0.
4. **`STORE_RELATIONS`:** same value. Its definition moved below `STORE_COUNTER_CONSTRAINTS`.
5. **Everything else is unchanged:** no renames, no signature changes, no change to `STORE_FUNCTIONS`, the attachment constants or any message text.

## Every check, with its verbatim result
1. `python3 -m py_compile db/apply_harness.py` → `py_compile exit: 0`, both before the commit and after it on the committed bytes.
2. `exercise3.py` (scratch, not committed; `exercise2.py` plus the two negatives, the `enforced` field, the native-values check, and all 25 new D4 cases on the pre-cure file), run against the final file with the 1b8c11db file as the pre-cure argument:
   - The first run exited 1 with `KeyError: 'enforced'`, raised by my exercise's own "extra UNIQUE" fixture row, which lacked the new key. I fixed the fixture row; the real query always returns the key.
   - Re-run: `exercise3 exit: 0`, `136 checks, 136 passed, 0 failed`.
   - The breakdown, counted with `grep -cE` over `cure3.out`:
     - 22 constant cross-checks.
     - 3 positives.
     - 92 negatives: D1 17, D2 13, D3 18, D4 31 (22 shape and 9 attachment), D5 13.
     - 6 sabotage stubs.
     - 13 `main()` compositions.
   - **New result lines:**
     - `PASS NEGATIVE refused by D4: shape: duplicate epoch CHECK under another name :: D4: unexpected or altered counter constraints: [('activation.global_source_epoch', 'c', (3,), 0, (), False, False, True, True, '', 'CHECK ((epoch >= 0…`
     - `PASS NEGATIVE refused by D4: shape: FK to notice_acts NOT ENFORCED with convalidated true :: D4: unexpected or altered counter constraints: [('activation.campus_control', 'f', (1, 4), 60010, ((1, 1), (4, 2)), True, True, True, False, 'aas', No…`
     - `PASS MAIN admission prints the predicted native values: proconfig, a regprocedure, 8 CHECK texts, 9 format_types, both FKs' enforced/validated`
   - **Sabotage:** `check_d1_functions … 13/17`, `check_d2_custody … 13/13`, `check_d3_privileges … 18/18`, `check_d4_shape … 22/22`, `check_d4_guards … 9/9`, `check_d5_sources … 13/13`.
   - **Pre-cure (1b8c11db):** `RED-ON-PRE-CURE ADMITTED` 25 lines (22 shape plus `global_epoch_before_update attached to spine.notices`, `control_before_update attached to notice_bundles`, `insert-only refusal on notice_acts dropped`), and `refused` 0.
3. **Red against fb7acfa0's harness** (file sha `95f63f74111fca93`): `exercise3 on fb7acfa0 exit: 1`, `136 checks, 133 passed, 3 failed`. The three failures:
   - `FAIL NEGATIVE refused by D4: shape: duplicate epoch CHECK under another name :: ADMITTED`
   - `FAIL NEGATIVE refused by D4: shape: FK to notice_acts NOT ENFORCED with convalidated true :: ADMITTED`
   - `FAIL MAIN admission prints the predicted native values: …`
4. `git commit -q -F commit-msg-followup.txt` → `commit exit: 0`. The trailers `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` are contiguous at the end.

## Not done, and why
- **Report file:** not saved (harness rule).
- **Push:** not done.
- **`test_tenancy_guard` and `test_suite_integrity`:** not run. The brief allows only byte-compile and the mocked exercise.
- **Database:** none, by brief.

## Open concerns
1. **No SQL has been executed.** These are still readings of PostgreSQL's rules, not observations:
   - `conenforced` itself;
   - the CHECK texts;
   - `proconfig`;
   - the `regprocedure` and `format_type` texts.

   The native run's capture now shows them, from the new line on admission or from the observed tuples in a refusal. Every mismatch fails closed.
2. **The admission output is now two long lines.**

## Revert (append-only)
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-definer-gate-4843" revert --no-edit 85b4e71b0fa1f20471e5453a64813463b5f6883d`

Add `fb7acfa0…` and `1b8c11db…` after it, in that order, to revert further. No container was started, and the scratch scripts under `.../scratchpad/4843/` are uncommitted.
