*Saved verbatim by the orchestrating hand from worker 5086's SubagentHandback message (DOOR-HARDENER1-b, the ruling-64(b) door over HARDENER-1, claude/hardener1-5081 at 0a8bbce92; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:24 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5086: the ruling-64(b) bypass door over HARDENER-1 (`claude/hardener1-5081` @ `0a8bbce92`)

I made none of what I judge. I did not make the investigation (5076), the build (5081), the witness or the register entry, and I did not read door 5085's work. I spawned no agent. I wrote nothing in W or H. Everything I ran used my scratchpad, and I deleted that at close.

**The bypass question: NO.** The unit weakens no existing checker, skips none and gives none a bypass. It makes exactly one landed-checker change, to `test_migrations.py`, and that change is complete, came red first, and goes no wider than migration 0129 needs.

## Opening (measured)
- Clock: `Mon Oct 12 06:03:37 IST 2026` at open, `Mon Oct 12 06:21:01 IST 2026` at close (`date`).
- W at open: HEAD `0a8bbce92105ce536fa55d992aeefb5c50e8eede`. `status --porcelain --ignored` showed only `!! db/__pycache__/`, `!! packages/__pycache__/`, `!! packages/spine/__pycache__/`, all there before I arrived. The delta log is five commits: `79341b132` (witness), `8dc005ba9` (migration), `f79eb9f79` (lint), `ea8c6695a` (map), `0a8bbce92` (register).
- Export: `git -C W archive … 0a8bbce92 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf`. I counted walled names (`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS`, `.env`) in the tar listing: `0`.
- Docker was up before any database run (`docker info` → `29.8.2`). Containers named 5086 at open: `0`.
- I read in full: investigator 5076's report, maker 5081's report, the header of 0009, all of 0047, THE_HANDOFF §8 with its index, and the whole of migration 0129 and the new witness.

## 1. The diff, and the assertion multiset
- `git diff --name-status a2eed0dfb..0a8bbce92 -- packages/spine/tests evals tools scripts .github db` gives `A db/migrations/0129_the_hardener_names_its_catalogs.sql`, `A packages/spine/tests/test_hardener_names_its_catalogs.py` and `M packages/spine/tests/test_migrations.py`. Nothing is under evals, tools, scripts or .github.
- Full numstat: `4 2 ARCHITECTURE_MAP.md`, `99 0` migration, `16 0 exchange/CHECKER_CHANGES.md`, `130 0` witness, `32 1 test_migrations.py`. That is 281 added lines.
- **AST comparison of base and tip.** I walked every `def test*` and collected the `assert*`/`fail*` calls and `assert` statements by `ast.unparse`:
  - tests: 10 at base, 10 at tip;
  - assertions: 34 at base, 34 at tip;
  - skip/expectedFailure markers: none at base, none at tip;
  - removed: 1 and added: 1. Both are in `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`: `self.assertEqual(sum((len(re.findall('ENABLE\\s+ALWAYS\\s+TRIGGER', s, re.IGNORECASE)) for s in stripped)), 106, "the ENABLE ALWAYS TRIGGER anchor moved. …")` became the same text with `107`.
- **The module's laws, imported base against tip:**
  - These are identical in pattern and flags: `_WEAKENING`, `_ANY_CREATE`, `_CREATE`, `_SELECT_INTO`, `_COLUMN_VOCABULARY`, `_DERIVED_VOCABULARY`, `_TABLE_OF`.
  - These are equal: `MIGRATION_ZERO`, `GLOBAL_TABLES`, `KNOWN_WIDENINGS`.
  - `ALLOWED_WEAKENINGS`: removed `[]`, changed `[]`, added `{'0129': ['CREATE OR REPLACE FUNCTION']}`. Keys go 63 → 64.
  - The test-method set is the same.
- Entry 32 (`exchange/CHECKER_CHANGES.md:732-733`) quotes both changes accurately:
  - "Before, the dict closed on `"0109": ["CREATE OR REPLACE FUNCTION"],` with no `"0129"` key. After, it closes on `"0129": ["CREATE OR REPLACE FUNCTION"],`". The bytes agree: the tip has `:1316` and `:1334`.
  - The anchor `106` → `107` agrees with `:1762`.

## 2. The allowlist key
- **How it works.** `test_no_silent_weakening_after_migration_zero` (`test_migrations.py:1590-1623`) builds `found = [" ".join(m.split()).upper() for m in _WEAKENING.findall(strip_comments(...))]` and asserts `found == allowed` exactly, in order, for the file's 4-digit prefix. The test checks equality, not subset. So `"0129": ["CREATE OR REPLACE FUNCTION"]` admits exactly one `CREATE OR REPLACE FUNCTION`, and no other enumerated shape, in any file numbered 0129. It pins no function name.
- On 0129 itself, `_WEAKENING.findall` gives `['CREATE OR REPLACE FUNCTION']`. The `COMMENT ON FUNCTION`, the `SET search_path` and the format literal match no shape.
- **Key removed, in a copy of the export:** exit 1, `Ran 10 tests in 0.519s`, `FAILED (failures=1)`, `AssertionError: Lists differ: ['CREATE OR REPLACE FUNCTION'] != []` "… 0129_the_hardener_names_its_catalogs.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE FUNCTION'] vs []. …"
- **AC-10's key.** The `ALLOWED_WEAKENINGS` of `claude/ac10-crash-5021` (`0ab86deae`, merge-base `a2eed0dfb`) differs from base only by `added: {'0129': "['CREATE OR REPLACE FUNCTION']"}`. The two lists are identical, so whichever unit lands second re-keys with no change in behaviour. AC-10's own 0129 also passes this unit's key.
- **Every other 0129 claimant on local branch tips, run against this unit's key.** I enumerated with `for-each-ref refs/heads` and `ls-tree db/migrations/` and found 24 tips carrying a 0129 file. Excluding this unit and AC-10 leaves 22 tips, 12 distinct file names and 13 distinct blobs. **All 22 are refused.**
  - 8 tips find `[]`: ac16-shield, ac9-bitemporal, appeals, j2-render-token, mind-claude, ra1-living-audience, th1-whole-chain, wire-twilio. Equality means a key carrying one CORF refuses a file carrying zero.
  - 3 fd1c tips (2 blobs) find `GRANT`×7 or ×8 plus `CREATE ROLE`.
  - gate-a-fake finds `['GRANT']`.
  - ov1 finds `DROP INDEX`×3.
  - 9 notification_activation_store tips (1 blob) find `CREATE ROLE`×2, `GRANT`×26 and `ALTER FUNCTION`.

## 3. The anchor move
- I re-counted with the test's own `strip_comments` and regexes:
  - 129 files (`0001…0129`): **ALWAYS 107**; 106 without 0129; 1 for 0129 alone;
  - **RLS 64**; 64 without 0129; 0 for 0129 alone.
  - So the +1 belongs entirely to 0129.
- **Why it moves.** `sqltext.strip_comments` keeps single-quoted strings and `$$` bodies verbatim; its quote branch and `_DOLLAR` branch append them unchanged. That means the literal at `0129:80`, `pg_catalog.format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I', …)`, is counted. `grep 'ENABLE ALWAYS TRIGGER %I'` finds the five dynamic spellings: 0034:54, 0035:76, 0046:67, 0047:73 and 0129:80. The 0129:46 hit is in a comment, which is stripped.
- **The three dated places, as the anchor's message asks** ("Re-measure it here AND in the docstring above (and in `_WEAKENING`'s note)"):
  - `_WEAKENING`'s note, `:1376-1379`: "Re-measured 2026-10-12 (maker 5081, HARDENER-1, 0129): the stripped ALWAYS anchor is 107 — 0129's replaced hardener carries the fifth dynamic `format('ALTER TABLE … ENABLE ALWAYS TRIGGER %I', …)` loop spelling — and ENABLE RLS stays 64; 106 is history."
  - the docstring, `:1740-1745`: "**Re-measured 2026-10-12 (maker 5081, HARDENER-1, 0129):** 129 migrations carry 107 comment-stripped ALWAYS occurrences and 64 ENABLE RLS. 0129 alone gives 1 and 0 …"
  - the assertion's comment, `:1758-1759`: "Re-measured 2026-10-12 (maker 5081, 0129): 107 = 106 plus the replaced hardener's one dynamic loop spelling; ENABLE RLS stays 64."
- **Could a replacement have left the anchor alone? No.**
  - Migrations are append-only records (0009 header: "a correction is a new record, never a silent rewrite"), so 0047's occurrence stays in the corpus.
  - Any `CREATE OR REPLACE` that restates the loop with the literal intact adds one more occurrence the scanner keeps.
  - Keeping the count at 106 would need one of two things. One is changing the literal (for example `'ENABLE ALWAYS ' || 'TRIGGER'`), which hides an ALWAYS statement from the anchor: that is an evasion, not a cure. The other is not replacing the body at all: a pin-only `ALTER FUNCTION … SET search_path`, which would carry an `ALTER FUNCTION` key instead and abandon 0009's "THE CURE IS IN THE BODY".
- **The anchor still does its job; nothing is blunted.** Removing any single ALWAYS occurrence from any file still moves 107 → 106 and turns the test red. The count was already lexical, with four dynamic loops counted once each. The docstring keeps dynamic spellings apart from literal statements and names all five. The one ceiling, "it refuses a changed count, not a changed loop of the same count", existed before this unit and is disclosed in entry 32 (`:738`). This unit does not widen it.

## 4. Replacing a security mechanism: the bypass question, driven
I ran `db_util.start_db()` from the export: container `spine-intake-test-pg-5086`, 129 migrations, latest `('0129', 129)`. Each leg ran in its own connection and its own transaction, and was rolled back. For control legs I swapped in 0047's body with `CREATE OR REPLACE` inside the same rolled-back transaction.

- **Function facts:**
  - `harden_graph_ri`: `proconfig ['search_path=pg_catalog, pg_temp']`, `prosecdef False`, owner `postgres`, ACL `['=X/postgres','postgres=X/postgres','spine_app=X/postgres']`.
  - The wrapper `harden_graph_ri_on_ddl`: `(None, False)`, unchanged.
  - Event trigger: `('graph_ri_stays_always','ddl_command_end','O','spine.harden_graph_ri_on_ddl',None)`, unchanged.
  - Default `search_path` is `"$user", public`.
- **Census of spine internal triggers:** `[('A', 456), ('O', 44)]` before, after the owner legs, and after the spine_app legs. This matches investigator 5076's baseline on 128 migrations.
- **The body is unchanged apart from the cure.** With whitespace normalised, 0047's body equals 0129's body minus `pg_catalog.` and minus the `SET` line: `True`. The unified diff shows only the four catalog qualifiers, the `format` qualifier and the pin. The predicate, the scope and the ALTER are the same.

| Leg (as owner unless stated) | 0129 body | 0047 body (control) |
|---|---|---|
| FK added, no shadow | `['A','A']` | `['A','A']` |
| stale `CREATE TEMP TABLE pg_trigger AS SELECT * FROM pg_catalog.pg_trigger`, then FK | `['A','A']` | `['O','O']` |
| short `CREATE TEMP TABLE pg_class (x int)`, then FK | DDL succeeds, `['A','A']` | `UndefinedColumn: column c.oid does not exist` |
| `public.<>` on `"char"` returning false, `SET LOCAL search_path = public, pg_catalog`, then FK | `['A','A']` (the pin holds) | `['O','O']` |
| exact-match `public.format(text,name,name,name)` returning `'SELECT 1'`, default search_path, then FK | `['A','A']` | `['O','O']` (captured) |
| same, but 0129 with `ALTER FUNCTION … RESET search_path` (qualifiers alone) | `['A','A']` | n/a |
| operator shadow, 0129 with the pin RESET | `['O','O']` (the pin is the operators' only defence, as disclosed) | n/a |
| `SET ROLE spine_app` (`current_user` = `spine_app`), `CREATE TEMP TABLE d5086_t` | fires: `pg_stat_xact_user_functions` `[('harden_graph_ri',1),('harden_graph_ri_on_ddl',1)]` | n/a |
| spine_app: forged full-copy `pg_trigger` with graph_edges' RI rows set to `O`, then temp DDL | admitted; the hardener read the real catalog and found nothing to do | `InsufficientPrivilege: must be owner of table graph_edges` |

- **Does 0129 admit anything 0047 refused? Only two things, and neither is a security property.**
  - A spine_app temp DDL in a session holding a forged catalog shadow. 0047's refusal came from reading the forgery, not from any law.
  - A short-column temp `pg_class`. 0047 already admitted full-copy and empty full-column shadows (investigator 5076, item 3b).
  - Could a newly admissible shadow reach some other function? I scanned all 121 functions in non-system schemas against every `pg_catalog` table and view name written unqualified: `[]`. Regex control: `(True, False)`.
  - No real trigger moved in any leg.
  - 0129 does not drop 0047's explicit `SELECT spine.harden_graph_ri()` in any way that matters: its own `CREATE OR REPLACE FUNCTION` and `COMMENT ON` are DDL that fire the event trigger, and the census matches.
- **`pg_catalog.format` against 0009's rule.** 0009's rule is "every function and every type is schema-qualified, which no search_path can redirect", so qualifying `format` follows it exactly. The maker's reason holds, and I established it by behaviour (row 5): under the default path, where `pg_catalog` is searched first, an exact-signature `public.format` still captured 0047's unqualified call. PostgreSQL treats candidates with different signatures equally regardless of path position and prefers the most exact argument matches: `(name,name,name)` beats `VARIADIC "any"`. Under 0129's pin `public` is off the path, so the qualifier is belt to the pin's braces, which is 0009's own shape.

## 5. Ruling 123
- `git diff --stat a2eed0dfb..0a8bbce92 -- tools/stranger_sources.json` prints nothing (exit 0).
- None of the 5 changed paths is among its 14 bound `files`; I grepped each path and every count is `0`.
- No bound file is touched, so no re-binding is owed.

## 6. Entry 32 (provisional), against the preamble (`CHECKER_CHANGES.md:3`)
- It is a tail append: hunk `@@ -725,0 +726,16 @@` on a 725-line base, +16 −0.
- It carries every field the preamble asks for:
  - **what changed**: the key and the anchor, quoted before and after, both accurate (§1);
  - **why** (`:734`);
  - **the refusal, recorded first** (`:735`). Its two texts match the ones I reproduced: with the key removed *and* the anchor at 106 (in effect the base checker), exit 1, `FAILED (failures=2)`, `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved. …` and `Lists differ: ['CREATE OR REPLACE FUNCTION'] != []`. `git diff --stat a2eed0dfb 8dc005ba9 -- packages/spine/tests/test_migrations.py` is empty, so at the migration commit the checker was still the base. The witness file is unchanged between `79341b132` and the tip;
  - **the re-witness** (`:736`);
  - **the collision** (`:737`): "Whichever lands second re-keys its number, its key and its anchor re-count.";
  - **the ceilings** (`:738`);
  - **the revert** (`:739`): the whole unit, newest first. The maker's reason holds: reverting `f79eb9f79` alone while 0129 stands turns `test_migrations` red, as reproduced above;
  - **the doors owed** (`:740`): ordinary and 64(b), fresh, "Neither has run";
  - **the digest after landing** (`:741`).
- What it does not yet have is the doors' names. Those are the hand's to fill at integration: door 5085 (ordinary) and **door 5086 (64(b), this report)**. See A3.

## 7. The `apply_harness.py` `named=` probe
- **How the regime works.**
  - `psql(…, named=)` in `db/apply_harness.py` is a refusal witness: on an expected failure, the refusing mechanism's name must appear in stderr, otherwise "EMPTY WITNESS".
  - 0009's anchor is pinned on three columns (the `ANCHOR_BODY`/`ANCHOR_CONFIG` block near `:146-155`, and the check near `:450-475`), and a SECURITY DEFINER census runs over every non-system schema (near `:495`).
  - The L6 header (`test_migrations.py:129-130`) and the L6 failure message both name `named=` harness re-witness as the bar.
- **This function has never had a harness probe.** `grep -c harden_graph_ri db/apply_harness.py` gives `0`. Both earlier replacements of this same function were re-witnessed in the suite, not in the harness: the 0046 entry (`:1100-1103`, "RE-WITNESSED in test_workorder.py … and (for the hardening) the coherence law's live replica-mode leg") and the 0047 entry (`:1126-1129`, "RE-WITNESSED in test_tenant_coherence.py …"). The 0088, 0089 and 0109 precedents carry probes because their laws are refusals.
- **Judgment: the harness's GREEN without a 0129 probe is an accepted bar, not a weakened one.**
  - It follows this function's own precedent.
  - The hardener's property is "a new key's RI triggers come out ALWAYS". That is a state, not a refusal.
  - The suite witness runs in the same oracle (`spine-statespec` shards in `evals/run_evals.py`) and carries an F3 leg that turns red if a later body drops the pin.
  - `ALTER FUNCTION` and `CREATE OR REPLACE FUNCTION` are both L6 shapes, so a later migration that un-pins it cannot land unreviewed.
- **The shape, if the hand asks for one:**
  - (i) a 0009-style pin: `harden_graph_ri`'s `coalesce(proconfig::text,…) || ' | ' || prosecdef` must equal `{"search_path=pg_catalog, pg_temp"} | false`;
  - (ii) a behavioural read in one `psql` session as `postgres`: `BEGIN; CREATE TEMP TABLE pg_trigger AS SELECT * FROM pg_catalog.pg_trigger; ALTER TABLE spine.graph_edges ADD CONSTRAINT <probe_fk> FOREIGN KEY (tenant_id) REFERENCES spine.tenants (tenant_id);`, then select the probe key's two `tgenabled` from `pg_catalog.pg_trigger` and require `A|A`, then `ROLLBACK`.
  - A `named=` refusal under `session_replication_role = replica` would need a child table where the probe key is the only FK that can refuse. On `graph_edges` the existing ALWAYS FKs would refuse first under their own names, which is an empty witness.
  - AC-10's unit faces the same question.

## 8. Runs, each once, from the pristine export (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5086 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`)
- `test_migrations`: `Ran 10 tests in 0.458s`, `OK` (exit read from `pipestatus`: 0)
- `test_hardener_names_its_catalogs`: exit 0, `Ran 3 tests in 27.397s`, `OK`
- `test_schema_immutability`: exit 0, `Ran 5 tests in 28.150s`, `OK`
- `test_graph_release`: exit 0, `Ran 22 tests in 25.314s`, `OK`
- `test_suite_integrity`: exit 0, `Ran 6 tests in 41.467s`, `OK`
- `test_tenancy_guard`: exit 0, `Ran 11 tests in 24.523s`, `OK`
- `python3 -P <export>/tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
- Person-data guard: `packages/spine/pii.py` `non_fictional_pii`, per added line and over the whole joined text of `git diff --unified=0 a2eed0dfb..0a8bbce92`: `added lines 281 in 5 files; hits 0`, whole-text kinds `[]`, exit 0.
- The new module is swept by `evals/statespec_shards.py` (`GLOB = "test*.py"`, `:140`).

## 9. Close
- W: HEAD `0a8bbce92105ce536fa55d992aeefb5c50e8eede`, porcelain the same three pre-existing ignored `__pycache__` entries. Unchanged.
- H: HEAD `a2eed0dfb…`, porcelain the hand's five entries. Unchanged. Its one ignored entry is `.claude/.oriented/` (mtime 18:47 yesterday), so nothing of mine.
- `db_util.stop_db()` ran (`docker rm -f -v`). `docker ps -a --format '{{.Names}}' | grep -c 5086` gives `0`, and volumes named 5086 give `0`.
- The export, the sabotage copy and the tar are deleted (`ls` of my scratch directory: "No such file or directory").

## BLOCKING
**None.**

## Advisory
- **A1. The collision with AC-10 covers two lines, not one.**
  - AC-10's 0129 (`0129_an_ambiguous_send_reconciles_or_resends.sql`, which replaces `spine.delivery_moves_are_lawful`) also contributes exactly 1 ALWAYS and 0 RLS. AC-10's branch also sets the anchor to `107` (`for s in stripped), 107,`, its `test_migrations.py:1778`).
  - Whichever lands second must renumber to 0130, add key `"0130"`, and move the anchor to **108**, dated in the three places.
  - Entry 32 says this ("its key and its anchor re-count"). The code comment above the key (`:1332-1333`) says only "re-keys".
  - The gate enforces all of it: L3, L6 and the anchor each turn red otherwise.
  - A textual merge that keeps both `"0129"` lines produces a duplicate dict key, and Python silently keeps the last. That is harmless here because the lists are identical, and L6 still refuses the renumbered file until a `"0130"` key exists.
- **A2. No harness probe for 0129: an accepted bar, with this function's precedent (item 7).**
  - It departs from the L6 header's stated `named=` bar, exactly as 0046 and 0047 did.
  - If the hand wants a probe before landing, the shape is in item 7 (a proconfig/prosecdef pin plus a shadowed-session `tgenabled` read).
  - The hand should decide the same way for AC-10.
- **A3. Entry 32 needs three things at integration.**
  - (a) Name the doors: 5085 (ordinary) and 5086 (64(b), bypass NO).
  - (b) Replace the maker-branch shas, which a rebase merge will change, as entry 1 records.
  - (c) Assign the final entry number and migration number together. The migration's version string, the key and the anchor prose all move with the file name.

## Could not verify
- I did not run the apply harness (`db-apply`), the full oracle, or the suite modules that hold the 0046/0047 re-witnesses (`test_tenant_coherence`, `test_workorder`). None is in my brief. The maker reports `db-apply: GREEN` over 129 files; I did not observe it.
- I did not run the witness module against 0047's body as a module. Its three scenarios' red outcomes under 0047's body come from my probe legs (rows 2–4 above), not from a module run.
- I did not compare the function's ACL against a 0128-only database. `CREATE OR REPLACE` keeps ownership and privileges by PostgreSQL's documented semantics; I read the tip's ACL only.
- Branch tips were read as they stood at 06:0x IST. Claimants come and go, so item 2's census is of that moment.

SAFE
