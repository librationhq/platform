*Saved verbatim by the orchestrating hand from worker 5085's SubagentHandback message (DOOR-HARDENER1-a, the ordinary door over HARDENER-1, claude/hardener1-5081 at 0a8bbce92; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:20 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5085: the ordinary door over HARDENER-1 (`claude/hardener1-5081` at `0a8bbce92`)

## Opening (measured)
- **Clock:** `Mon Oct 12 05:53:37 IST 2026` at start and `Mon Oct 12 06:12:52 IST 2026` at close, both read with `date`. The brief said "past 06:00", but the clock read 05:53 at start.
- **W at start and at close:** `git rev-parse HEAD` returned `0a8bbce92105ce536fa55d992aeefb5c50e8eede`, branch `claude/hardener1-5081`, porcelain 0 lines both times.
- **H at close:** HEAD `a2eed0dfb42a3416b5ef437168285d245d555c81`. Porcelain shows exactly the hand's five entries (`M session/HANDOFF_LOG.md`, plus `??` for `exchange/FLOOR-ENUMERATIONS.md`, `exchange/RULINGS_2026-10-11.md`, `exchange/digests/cost-ledger-2026-10-11.md` and `exchange/session-2026-10-11-claude/`). I wrote nothing in H.
- **The export:** made with `git -C W archive -o <scratch>/5085/tip.tar 0a8bbce92 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf`.
  - `ls -d` failed with "No such file or directory" for all three walled names.
  - `find` found no `*DOSSIER*`, no `crucible/ANSWERS*` and no `.env`.
  - The tarball has 1757 regular entries.
- **Read in full before starting:** THE_HANDOFF §8 and §8.8, investigator 5076's report, and maker 5081's report.
- **Python:** `Python 3.14.3`.
- **Process disclosure:** `python3 -I` ignores `PYTHONDONTWRITEBYTECODE`.
  - So my first `db_util` import and the brief's apply-harness command wrote `__pycache__` into my export, never into W.
  - I removed the caches. Before the module runs, `diff -rq` against a fresh untar exited 0. The harness's own `db/__pycache__` was removed before `archmap`.

## Item 1: the delta
`git -C W diff --numstat a2eed0dfb..0a8bbce92`:
```
4	2	ARCHITECTURE_MAP.md
99	0	db/migrations/0129_the_hardener_names_its_catalogs.sql
16	0	exchange/CHECKER_CHANGES.md
130	0	packages/spine/tests/test_hardener_names_its_catalogs.py
32	1	packages/spine/tests/test_migrations.py
```
- Five files. Added lines: 130+99+32+4+16 = 281.
- `git log --oneline` lists the five commits in the brief's order. `merge-base --is-ancestor a2eed0dfb 0a8bbce92` exited 0.
- None of the five is in `tools/session.py`'s `SEALED` list (lines 108–121). No other sealed name (`1_Vision.md`, `CAMPAIGN_CONTRACT.md`) is touched.
- The sha256 prefixes match the maker's table: `919e8642d1ff0b49` (0129), `6979531830c0b285` (test_migrations), `b7fc1553312c2668` (the witness).
- Red came first, by commit order: `79341b132` adds only the witness (130+), and `8dc005ba9` adds only 0129.

## Item 2: the migration's body against 0047's
I took the function bodies (0047 lines 55–76, 0129 lines 60–83), stripped comments, and ran `diff`:
```
2c2,4  < LANGUAGE plpgsql AS $$            > LANGUAGE plpgsql / SET search_path = pg_catalog, pg_temp / AS $$
7,9c9,11  pg_trigger / pg_class / pg_namespace  ->  pg_catalog.pg_trigger / pg_catalog.pg_class / pg_catalog.pg_namespace
14c16  FROM pg_attribute a  ->  FROM pg_catalog.pg_attribute a
19,20c21,22  EXECUTE format(  ->  EXECUTE pg_catalog.format(   (format string byte-identical; continuation re-indented)
```
- Nothing else in the body moved. The loop is the same row for row: same predicate, same `%I.%I` ALTER, no SECURITY DEFINER clause.
- 0129's statements are exactly `BEGIN`, `CREATE OR REPLACE FUNCTION`, `COMMENT ON FUNCTION`, the `schema_migrations` insert, and `COMMIT` (lines 58–99). There is no event trigger, no wrapper, no state, and no explicit `SELECT spine.harden_graph_ri()`.

**Fresh database, all 129 migrations** (`SPINE_TEST_WORKER=5085 db_util.start_db()`, container `spine-intake-test-pg-5085`, port 10586, image `pgvector/pgvector:pg18`):
- `SELECT proname, proconfig, prosecdef …` returned `harden_graph_ri|{"search_path=pg_catalog, pg_temp"}|f|spine` and `harden_graph_ri_on_ddl||f|spine`.
- Latest `schema_migrations` row `0129`; 129 rows in all.
- Spine's internal triggers: `A|456`, `O|44`. Joined to `pg_constraint` with `contype='f'` they are the same 456/44, all in `spine`. This is investigator 5076's baseline, unchanged.
- The hardener's own predicate, run as a query, returned 0 soft tenant-scoped RI triggers.
- The event triggers are `graph_ri_stays_always|ddl_command_end||O|spine.harden_graph_ri_on_ddl()` and nothing else.

## Item 3: the witness, red then green
- **Green on the pristine export**, before any sabotage: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5085 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_hardener_names_its_catalogs -v` exited 0. Output: `Ran 3 tests in 48.531s`, `OK`, with F1, F2 and F3 each `ok`.
- **Red on 0047's body:** I spliced `git show a2eed0dfb:db/migrations/0047_…sql` lines 55–76 over 0129 lines 60–83. Beforehand, `cmp` of that `git show` against the export's 0047 exited 0. The run exited 1 with `Ran 3 tests in 31.881s`, `FAILED (failures=3)`:
  - **F1:** `AssertionError: Lists differ: ['O', 'O'] != ['A', 'A']`, with message `stale pg_trigger shadow: the new foreign key's RI triggers are ['O', 'O'], not ENABLE ALWAYS…`. The failure is at the shadowed leg; the clean control before it passed.
  - **F2:** `AssertionError: a temp pg_class with one column made the owner's DDL fail — the hardener read it: UndefinedColumn: column c.oid does not exist`.
  - **F3:** `AssertionError: Lists differ: ['O', 'O'] != ['A', 'A']`, with message `operator ahead of pg_catalog: …`.
  - **Audit control on the same database:** my live sibling-audit query (item 7) returned `spine.harden_graph_ri()` against `pg_attribute`, `pg_class`, `pg_namespace` and `pg_trigger`, and `proconfig` was NULL. So the audit query catches the defect.
- **Restore:** I copied the saved original back. `cmp` against a fresh untar exited 0, and `git show 0a8bbce92:db/migrations/0129_…sql | cmp -` exited 0. Before the module runs, `diff -rq` of the whole export against a fresh untar exited 0.

## Item 4: investigator 5076's owner-path attack on the new body
All runs were as `postgres`, the owner of `spine.graph_edges` (`relowner` = `postgres`), with session `search_path` `"$user", public`.
- **Attack (committed):**
  - `CREATE TEMP TABLE pg_trigger AS SELECT * FROM pg_catalog.pg_trigger` returned `SELECT 601`. The unqualified name resolved to `pg_temp_135`.
  - `ALTER TABLE spine.graph_edges ADD CONSTRAINT d5085_fk FOREIGN KEY (tenant_id) REFERENCES spine.tenants(tenant_id)` returned `ALTER TABLE`.
  - Shadow rows 601 against real rows 605, so the shadow was stale and in effect. In-session states read `A,A`.
  - From a fresh connection, read from `pg_catalog.pg_trigger`: `graph_edges|A,A` and `tenants|A,A`. Then I dropped the constraint (count 0).
- **Control without the shadow:** `d5085_ctrl_fk` read `graph_edges|A,A` and `tenants|A,A`. Dropped.
- **Short-column shadow**, one transaction: `CREATE TEMP TABLE pg_class (x int)` returned `CREATE TABLE`, and the unqualified `pg_class` had 1 column. The owner's `ADD CONSTRAINT d5085_short_fk` returned `ALTER TABLE` with states `A,A`. So the DDL succeeds and the hardener never reads the shadow. `ROLLBACK`, then 0 `d5085%` constraints.
- **Beyond the brief**, one transaction rolled back: empty temp `pg_namespace` and `pg_attribute` shadows, plus a decoy `public.format(text,name,name,name)` returning `'SELECT 1'`. The FK's states still read `A,A`. After rollback, no `public.format` remained.
- **The same attack on 0047's body**, on a database built from 0001–0128 only: in-session `O,O`, and from a fresh connection `graph_edges|O,O` and `tenants|O,O`. The investigator's defect reproduced.
- **Census after the item-4 runs** (on the 129-migration database): `A|456`, `O|44`, 0 `d5085%` constraints.
- **Apply-path check:** applying 0129's file by `psql -v ON_ERROR_STOP=1` over that poisoned 0128 database exited 0. `proconfig` read `{"search_path=pg_catalog, pg_temp"}`, and `d5085_fk` read `graph_edges|A,A` and `tenants|A,A`. Applying 0129 repairs the poisoned triggers (see A1). I then dropped the constraint and ran `stop_db()`.

## Item 5: the maker's sabotages
- **(a) Pin removed, qualifiers kept** (the single `SET search_path` line deleted): exit 1, `Ran 3 tests in 42.467s`, `FAILED (failures=1)`. Only F3 failed: `Lists differ: ['O', 'O'] != ['A', 'A']`, with message `operator ahead of pg_catalog…`.
- **(b) Qualifiers removed (the four catalogs and `format`), pin kept:** exit 0, `Ran 3 tests in 33.352s`, `OK`. This confirms the named ceiling.
- **Is a witness for (b) possible?** Not by behaviour.
  - Under the pin, `pg_catalog` is searched before `pg_temp`, and no other relation can carry those names inside `pg_catalog`. So unqualified and qualified names resolve identically.
  - Only a source scan (`prosrc` or the migration text) could see it. The witness header's `ponytail:` already names that as the upgrade path.
  - Every unsafe combination is red: losing the pin reds F3, and losing both pin and qualifiers reds F1, F2 and F3 (the 0047 run).
  - The one green combination, qualifiers missing with the pin held, is safe by behaviour.
  - I agree with the investigator and the maker that the pin is the only protection the operators have.

## Item 6: the lint and the anchor
- **`test_migrations` at tip:** exit 0, `Ran 10 tests in 0.569s`, `OK`.
- **With the `"0129"` key removed** (one line, 1334, deleted): exit 1, `Ran 10 tests in 0.501s`, `FAILED (failures=1)`. The failure is `test_no_silent_weakening_after_migration_zero`: `AssertionError: Lists differ: ['CREATE OR REPLACE FUNCTION'] != []`, with message `0129_the_hardener_names_its_catalogs.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE FUNCTION'] vs []…`. The file was restored, and `cmp` against the tarball's copy exited 0.
- **Anchors**, recomputed with the test's own `strip_comments` and regexes over the export's `[0-9]*.sql`:
  - ALWAYS: all 129 give `107`, without 0129 `106`, 0129 alone `1`.
  - RLS: `64`, `64`, and `0`.
  - Files whose stripped code carries a `format('ALTER TABLE … ENABLE ALWAYS TRIGGER` literal: `['0034', '0035', '0046', '0047', '0129']`.
- **Why 107:** `strip_comments` drops comments but keeps string literals. 0129's only uncommented `ENABLE ALWAYS TRIGGER` is the format literal on line 80; its header mention on line 46 is a comment and is stripped. That literal is the fifth dynamic loop spelling.
- The assertion sits in `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (def at test_migrations.py:1625), dated in its comment, its docstring and `_WEAKENING`'s note.
- **The key's comment names the collision** (test_migrations.py:1332–1333): `claude/ac10-crash-5021` adds its own `"0129"`. Read-only, I confirmed the AC-10 branch (`0ab86deae…`) carries `db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql` and `"0129": ["CREATE OR REPLACE FUNCTION"]` at its test_migrations.py:1350.

## Item 7: the sibling audit
- **Live check**, 129-migration database: every function in a non-`pg_%`, non-`information_schema` schema, `lower(prosrc)` matched against each `pg_catalog` relation of relkind `r` or `v` with an unqualified-name regex. Result: `functions|121|catalog rels|144|hits|0`.
  - Re-run without excluding a preceding `"`: `0`.
  - Regex control: unqualified `t`, qualified `f`.
  - On 0047's body the same query hits `harden_graph_ri` four times (item 3).
- **The brief's grep** (`grep -nE '(FROM|JOIN)\s+pg_[a-z_]+' db/migrations/*.sql`, minus lines containing `pg_catalog.`) hits:
  - 0034:46–48, a `DO $$` block (lines 41–56), run once at apply;
  - 0035:67–69, the first `CREATE FUNCTION spine.harden_graph_ri` (61–78), since replaced;
  - 0046:56–58 and 62, `CREATE OR REPLACE` (48–70), replaced;
  - 0047:61–63 and 68, the body 0129 replaces;
  - 0109:132–133, inside `DO $scan$` (from line 124); 0109's one function, `is_visible_text` (line 90), is not in the hit set.
- This matches the maker's table and the investigator's classification. No standing function carries the defect after 0129.

## Item 8: the `apply_harness.py` question
**The apply harness's GREEN without a probe is enough. The hand need not ask for one before landing.** Four reasons:
1. **The harness never reads the hardener.** `grep -n "harden_graph_ri\|tgenabled"` over the export's `db/apply_harness.py` found no hits. Its `proconfig` pin covers only `spine.current_tenant` (`ANCHOR_CONFIG`, line 155, the 0009 precedent). Its GREEN shows that 0129 applies on real PostgreSQL ("applied 0129_… · sha reconciled 919e8642d1ff…") and that the existing laws hold.
2. **The precedent for this same function is a suite re-witness.** The `"0046"` and `"0047"` keys, the two earlier `CREATE OR REPLACE` bodies of `harden_graph_ri`, cite `test_workorder.py` and `test_tenant_coherence.py`, not a harness probe (test_migrations.py:1100–1102 and 1126–1128). `"0034"`, `"0035"` and `"0055"` are likewise suite-cited.
3. **L6's bar is worded for a weakened law** (test_migrations.py:129–130: "the weakened law is re-witnessed … `named=`"). 0129 weakens nothing; the shape list is the tripwire flagging a strengthening.
4. **The witness is the stronger instrument here.** A `named=` probe matches a refusal's words, and this cure's behaviour is a trigger state. The new module is in the flat `test*.py` glob (`evals/statespec_shards.py:140`), so the same oracle runs it. F3 already reds the day a later body drops the pin.

The AC-10 unit faces the same question on its own merits: a probe is owed there only if its 0129 weakens a law that the suite does not re-witness. I did not judge AC-10.

## Item 9: modules, once each, from the export
Each was run as its own call with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5085 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, output captured to a file, exit read directly with no pipe.

| module | exit | result |
|---|---|---|
| test_hardener_names_its_catalogs | 0 | `Ran 3 tests in 48.531s` / `OK` (item 3's run on the pristine export; not re-run, to keep once each, and the restore is proven by `cmp` and `diff -rq`) |
| test_graph_release | 0 | `Ran 22 tests in 23.022s` / `OK` |
| test_migrations | 0 | `Ran 10 tests in 0.569s` / `OK` |
| test_schema_immutability | 0 | `Ran 5 tests in 30.935s` / `OK` |
| test_tenancy_guard | 0 | `Ran 11 tests in 26.615s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 42.260s` / `OK` |
| test_fictional_register | 0 | `Ran 13 tests in 13.423s` / `OK` (run in an indexed copy: `git init` plus `git add -A`, 1757 files in `git ls-files`, equal to the tarball's 1757; the module resolves ROOT from `__file__`, lines 85–87) |

- **Apply harness:** run once with `python3 -I -c "…h.CONTAINER='spine-scratch-pg-5085'; sys.exit(h.main())"`. Exit 0, 129 `• applied` lines including `0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`, and the line `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. archmap sets ROOT from `__file__`.
- **Person-data guard:** `packages/spine/pii.py`'s `non_fictional_pii`, run by a scratch script over every `+` line of `git -C W diff -U0 a2eed0dfb..0a8bbce92`, with no exemptions, printed `person-data: 0 hit(s) over 281 added line(s) in 5 file(s)`, exit 0.

## Item 10: close
- W: HEAD `0a8bbce92105ce536fa55d992aeefb5c50e8eede`, porcelain 0 lines (unchanged).
- H: porcelain shows exactly the five hand entries (unchanged).
- `docker ps -a --format '{{.Names}}' | grep -c 5085` printed `0`.
- The export (`src`), the indexed copy, both pristine untars, the variants and `tip.tar` are deleted (`ls -d <scratch>/5085/src`: No such file or directory). Only my scripts and run captures remain, under `<scratch>/5085/`.

## BLOCKING
**None.**

## Advisory
- **A1. One sentence in 0129's header says less than the migration does.** Lines 50–52 say the file "does not re-run the function". That is true of explicit calls only.
  - 0035's tag-free `ddl_command_end` event trigger fires on 0129's own `CREATE OR REPLACE FUNCTION` and `COMMENT ON`, and runs the new body.
  - Measured: on a 0128 database poisoned to `O,O`, applying 0129 left `A,A`. So an upgraded deployment that was once hit is repaired by the apply itself.
  - The behaviour is better than the sentence. A clause when the hand assigns the number would make the record exact. It is optional.
- **A2. The AC-10 collision is caught by the gate, but the second landing must recount.**
  - Python silently keeps the last of two duplicate dict-literal keys.
  - If the second unit to land renames its file and leaves a duplicate `"0129"` key, L6 still refuses the renamed version, which has no key, and L3 holds the corpus gapless. So this is not a hole.
  - The ALWAYS and RLS anchors must still be recounted over the merged corpus, because AC-10's 0129 may carry its own spellings.
- **A3. The `spine_app` short-column shadow now succeeds where it used to fail.** It used to abort its own `CREATE TEMP TABLE` (door 5001's finding, investigator item 3a); after 0129 the hardener ignores it.
  - That refusal was a side effect of the defect, not a guard.
  - The live audit finds no standing function that reads catalogs unqualified, so such a shadow reaches only that session's own unqualified reads.
  - I did not drive the `spine_app` path myself (see Could not verify).
- **A4. Commit trailers.** The commits carry `Claude-Session: libration-phase-1-784211` and no `Landing-Basis`, as the maker's report says its brief directed. The basis line is the hand's to add at integration (`evals/check_landing.py`).

## Could not verify
- The untrusted `spine_app` role's paths under the new body. I drove only the owner (`postgres`) paths named in item 4.
- Whether any production, CI or operator path plants a catalog-named temp relation in an owner session. This is the same gap as investigator 5076's.
- The maker's two-failure red for `test_migrations` at `8dc005ba9` (the L6 red plus `107 != 106`). I did not check out that commit. I reproduced the L6 red at tip by removing the key, and my anchor recount (107 against the 106 that commit's assertion held) implies the second failure.
- The 64(b) bypass question (does the key or the anchor move admit anything beyond 0129?) belongs to a separate door. I note only that L6 compares the exact per-version shape list for equality.
- The full oracle, CI, and the merged state with AC-10. None of these was run; they are outside a door's line.

SAFE
