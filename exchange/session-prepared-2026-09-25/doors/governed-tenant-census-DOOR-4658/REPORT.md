*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DOOR 4658 — report on maker 4657's commit 15f810a4 (path 13: tenant-coherence census anchors to the 0127 catalogue)

Door: Claude Opus 5.5, worker id 4658, container `spine-intake-test-pg-4658`, port `python3 -c 'print(5501+4658)'` → `10159`. I built none of this. Written incrementally.
WT = `~/Work/.libration-platform-worktrees/gh-tenant-census-4657`. S = my scratch `…/scratchpad/4658/`.

## 0. The pin

- `git -C "$WT" rev-parse HEAD` → `15f810a4355de3bca0f00bd31ee60158e22a5b17` (matches the brief).
- `git -C "$WT" status --porcelain` → nothing printed (exit 0).
- `git -C "$WT" rev-parse HEAD^{tree} HEAD~1` → `bfe5695a6f35effe2b906358eab6ea0aba52202b` / `fa196756d50c3d80d6f5aa6672aac9fabc67a08c` (tree and parent match the brief). Branch `claude/gh-tenant-census-4657`.
- Read before writing records: `exchange/THE_HANDOFF.md` §3.14–§3.18, §8, §8.8 (in WT).
- Docker pre-state: `docker info --format '{{.ServerVersion}}'` → `29.8.1`; `docker ps -a --filter name=spine-intake-test-pg-4658 --format '{{.ID}} {{.Names}}'` → nothing printed; `docker volume ls -q | wc -l` → `7`; `docker ps -a --format '{{.Names}} {{.Status}}'` → `spine-intake-test-pg-85 Up 17 minutes`, `spine-intake-test-pg-1019 Exited (0) 2 weeks ago`, `spine-intake-test-pg-732 Exited (0) 2 weeks ago` (none mine; none touched).

## 1. The maker's disclosures, re-derived first

- **Port.** The brief (`…/scratchpad/briefs/governed-tenant-census-MAKER-4657.md`, its "Walls" list, the container bullet) reads `port 11158 = 5501+4657`. `python3 -c 'print(5501+4657, 5501+4658)'` → `10158 10159`. `packages/spine/tests/db_util.py` derives `PORT = 5501 + WORKER` (its line `PORT = 5501 + WORKER`, beside `CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")`). The brief's arithmetic is wrong; the maker's correction (10158) is right, and its `delta_0127.py` asserts `db_util.PORT == 5501 + 4657`. **Disclosure holds.** My own port is 10159, derived by `db_util`, never typed.
- **Extra trailer line.** The brief gives three trailer lines (Landing-Basis, Claude-Session, Co-Authored-By Fable 5.1). The commit carries those three verbatim and in order, plus `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` as the fourth line of the same contiguous paragraph (§8 below, pasted). **Disclosure holds.** The maker's claim that check 3 accepts it, read from source only (I did not run `evals/check_landing.py`; the brief does not name it): `check_trailers` needs `read_basis` to find exactly one `landing-basis`, a `*-Session` key, and `co-authored-by` among the keys (`evals/check_landing.py:check_trailers`, the `if ATTRIBUTION_TRAILER not in keys` line). The singular-trailer comment names only the basis ("a commit carrying more than one is refused BY NAME in check 3", beside `BASIS_TRAILER = "landing-basis"`). By the source, a second `Co-Authored-By` is not refused.
- **Pre-existing `archmap --check` red.** At HEAD: `env -C "$WT" python3 -B tools/archmap.py --check` → `archmap-head-exit=1`. At fa196756, in the detached acceptance worktree (read-only, no file written): `env -C "…/acceptance-fa196756" python3 -B tools/archmap.py --check` → `archmap-fa196756-exit=1`. The output is identical at both: `cmp run5-archmap-fa196756.txt run3-archmap-head.txt` → `cmp-exit=0`. Verbatim, both:
  ```
  archmap: ARCHITECTURE_MAP.md differs from regeneration at line 15
    committed: **96 modules · 455 public symbols**
    generated: **97 modules · 474 public symbols**
  regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md
  ```
  So it is pre-existing and this change does not cause it. This check is stronger than the maker's partial `git archive` control, because the acceptance worktree is a full checkout at fa196756. `tools/archmap.py:_modules` also excludes `packages/spine/tests/`, and the commit adds no file (see §2).
- **"What I did not do."**
  - It did not regenerate `ARCHITECTURE_MAP.md`, and it did not edit `fix_plan.md` or `session/HANDOFF_LOG.md`. `git -C "$WT" diff --numstat fa196756 HEAD` names one file only (§2).
  - It did not push: `git -C "$WT" rev-parse --abbrev-ref --symbolic-full-name '@{u}'` → `fatal: no upstream configured for branch 'claude/gh-tenant-census-4657'`, and `git -C "$WT" branch -r --list '*gh-tenant-census*'` → nothing.
  - W2 did not move: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` → `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
  - It gives a reason for skipping `test_tenancy_guard`: no SQL was edited. My AST mask (§2) confirms that reason.
  - Its claim that it did not read the root discovery capture is about its own reading. I cannot check it (see Could not verify).
  - Its claim about records restating the pins holds. `git -C "$WT" grep -n -E '\b348\b|governed.{0,40}\b35\b|RI trigger count' HEAD -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env'` → 4 hits in `fix_plan.md` (lines 72, 76, 87, 99), 4 in `session/HANDOFF_LOG.md` (1303, 1306, 1317, 1329) and 1 in the test file. The record hits are quotations of an earlier landing's `HEAD~1`/`HEAD` grep, not live restatements of the pin.
- **"Could not verify."** CI is not run; I cannot run it either. Local Python is `python3 --version` → `Python 3.14.3`, and CI installs 3.12: not the same oracle. The maker's volume-count caveat is correct, and I measured why it matters (§9): the machine-wide count moved during my run because of other workers' containers. The 0127-may-change caveat stands (Advisory A5).
- **Its other side claims hold.**
  - File sha256 before: `git show fa196756:… | shasum -a 256` → `5a88a54f1013bb34…`, `wc -l` → `504`.
  - After: `c645baabf36a9e06…`, `532`.
  - Added lines over 79 characters (counted in characters by Python, not bytes by awk): `[(393, 80)]`, one line, as the maker said.

## 2. Shape: one file, two integers, two prepended entries, nothing else

- `git -C "$WT" diff --numstat fa196756 HEAD` → `32	4	packages/spine/tests/test_tenant_coherence.py` (the only line). `git -C "$WT" rev-list --count fa196756..HEAD` → `1`.
- `git -C "$WT" diff -U0 fa196756 HEAD` has three hunks: `@@ -285,2 +285,18 @@`, `@@ -365 +381 @@`, `@@ -367 +383,13 @@`. Removed lines: `grep -c '^-[^-]'` → `4`. Added lines: `grep -c '^+[^+]'` → `32`. The four removed lines, verbatim:
  ```
  -            governed, 35,
  -            f"the governed foreign-key count moved to {governed} (33 → 35 "
  -            len(triggers), 348,
  -            "(336 → 348 on 2026-09-15: 0124's `spine.ai_prose` added THREE "
  ```
  Every other pre-existing line is outside every hunk, so it is byte-identical.
- The word-level diff, `git -C "$WT" diff --word-diff=porcelain fa196756 HEAD | grep -n '^-'`, removes exactly four tokens (plus the file header):
  ```
  13:-35,
  17:-(33
  67:-348,
  73:-"(336
  ```
  - `35,`→`50,` and `348,`→`440,` are the two pins.
  - `(33`→`(35 → 50 "` opens the governed entry. The tokens `→ 35 "` stay as context after the new entry's final `Before: 33`, so `33 → 35` survives at the new entry's tail.
  - `"(336`→`"(348 → 440 on 2026-09-29: …`. The last added RI line is `"336`, followed by the unchanged context `→ 348 on 2026-09-15: 0124's …`. The only change to the old RI line is that its `(` moved to the head of the new entry.
- **Rendered-message proof, stronger than line diff** (`S/render.py`, which evaluates each message expression by `ast` at fa196756 and at HEAD, joined as a failure prints it). For both messages:
  - The head up to `(` is unchanged: `'the governed foreign-key count moved to 50 ('` and `'the internal RI trigger count moved to 440 ('`.
  - The **whole old message after `(` is a byte-exact suffix of the new message**: `True` for both.
  - The inserted entry ends with `Before: `: `True` for both.
  - Every older word is therefore present, in its old order, byte for byte.
  - Parentheses balance: governed `open= 18 close= 18` (was 9/9), RI `open= 11 close= 11` (was 8/8).
- **No SQL, derivation, predicate, regex, skip, negative test or other assertion changed.** `S`-side AST mask: I parsed the file at both revisions, replaced only the two pinned constants and the two message expressions with placeholders, and compared `ast.dump`. Result: `normalised sites before/after: 2 2 | AST identical after masking the two pins and the two messages: True`. Every SQL string, predicate, `assertRaises` and decorator is identical. `git -C "$WT" diff --quiet fa196756 HEAD -- packages/spine/tests/test_rls_probe.py packages/spine/tests/db_util.py db/ evals/ tools/` → `other-paths-diff-exit=0`.

## 3. The arithmetic, re-derived with my own worker and my own queries

**Green at HEAD.** `env -C "$WT" SPINE_TEST_WORKER=4658 python3 -B -m unittest -v packages.spine.tests.test_tenant_coherence packages.spine.tests.test_rls_probe > S/run1-head-green.txt 2>&1; echo "exit=$?"` → `exit=0`. All 11 per-test lines end `... ok` (six in test_tenant_coherence, five in test_rls_probe), then:
```
Ran 11 tests in 34.063s

OK
```

**Independent measurement** (`S/measure_0127.py`, my own script, not the maker's).
- **Queries.** They are mine:
  - the census: every `tgisinternal` trigger on a table in a non-system schema that has a live `tenant_id` column, left-joined to its `pg_constraint`;
  - the FK list: every `contype = 'f'` in a non-system schema, with its columns, its referenced columns, whether each side has `tenant_id`, and its internal-trigger count;
  - governed: an FK whose referenced table has `tenant_id` and is not `spine.tenants`.
- **Cross-check.** The script also runs the test file's own two census queries, extracted by `ast`. The SQL is identical at both revisions (§2).
- **Method.** `db_util.start_db()` with `db_util.MIGRATIONS` truncated to the first 126 (it asserts 127 files and that the last is `0127_`). It measures, applies 0127 by `docker exec … psql -v ON_ERROR_STOP=1`, measures again, then runs `db_util.stop_db()` in a `finally`.
- **First attempt.** It exited 1. A stray query of mine named `spine.emergency_handoff_settings` at 0126, where the table does not exist yet (`psycopg.errors.UndefinedTable`). The `finally` removed my container, and the filter printed nothing afterwards. I deleted that line and re-ran.

`env -C "$WT" SPINE_TEST_WORKER=4658 python3 -B S/measure_0127.py > S/measure.txt 2>&1; echo "exit=$?"` → `exit=0`. Verbatim head:
```
through 0126: test-query governed=35 mine=35; test-query census=348 mine=348
through 0127: test-query governed=50 mine=50; test-query census=440 mine=440
settings table columns: ['version', 'provisional', 'settings']
FKs removed by 0127: []
FKs added by 0127: 24
census triggers removed: []
census triggers new: 92
new census triggers not ENABLE ALWAYS: []
all census triggers not ENABLE ALWAYS at 0127: []
new census triggers whose constraint is not an added FK: []
...
sum census over added FKs = 92; governed added = 15
```
So 0127 alone moves the governed count by 15 (35→50) and the census by 92 (348→440):
- My definitions and the test's agree at both points.
- The census triggers removed by 0127: none.
- Every new census trigger belongs to one of the 24 new FKs. That excludes a deferrable-unique trigger, and the three `CREATE CONSTRAINT TRIGGER zz_eh_*` do not enter the census (they are not `tgisinternal`).
- Every census trigger at 0127 reads `tgenabled = 'A'`.

**The 24 FKs 0127 adds.** Each row is measured (`S/measure.txt`) and backed by its `REFERENCES` line in `db/migrations/0127_governed_emergency_handoff.sql`. `grep -c 'REFERENCES'` → `24`. All tables are schema `spine`. The "tenant_id?" column says whether the referenced table has a `tenant_id` column. Every FK has 4 internal triggers.

| # | referencing (cols) | referenced (cols) | 0127 line | tenant_id? | census | governed |
|---|---|---|---|---|---|---|
| 1 | emergency_handoff_artifacts (tenant_id) | tenants (tenant_id) | 94 | yes (registry) | +4 | no |
| 2 | emergency_handoff_artifacts (settings_version) | emergency_handoff_settings (version) | 111 | **no** | +2 | no |
| 3 | emergency_handoff_artifacts (tenant_id, replaces_artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) — self | 115 | yes | +4 | yes |
| 4 | emergency_handoff_artifacts (tenant_id, ratifier_operator_id) | operators (tenant_id, operator_id) | 116 | yes | +4 | yes |
| 5 | emergency_handoff_artifacts (tenant_id, owner_operator_id) | operators (tenant_id, operator_id) | 117 | yes | +4 | yes |
| 6 | emergency_handoff_artifacts (tenant_id, graph_release_ref) | graph_releases (tenant_id, release_id) | 118 | yes | +4 | yes |
| 7 | emergency_handoff_heads (tenant_id) | tenants (tenant_id) | 121 | yes (registry) | +4 | no |
| 8 | emergency_handoff_heads (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | 124 | yes | +4 | yes |
| 9 | emergency_handoff_revocations (tenant_id) | tenants (tenant_id) | 127 | yes (registry) | +4 | no |
| 10 | emergency_handoff_revocations (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | 137 | yes | +4 | yes |
| 11 | emergency_handoff_revocations (tenant_id, replacement_artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | 138 | yes | +4 | yes |
| 12 | emergency_handoff_revocations (tenant_id, revoker_operator_id) | operators (tenant_id, operator_id) | 139 | yes | +4 | yes |
| 13 | emergency_handoffs (tenant_id) | tenants (tenant_id) | 142 | yes (registry) | +4 | no |
| 14 | emergency_handoffs (tenant_id, card_id) | cards (tenant_id, card_id) | 170 | yes | +4 | yes |
| 15 | emergency_handoffs (tenant_id, artifact_id) | emergency_handoff_artifacts (tenant_id, artifact_id) | 171 | yes | +4 | yes |
| 16 | emergency_handoffs (tenant_id, owner_operator_id) | operators (tenant_id, operator_id) | 172 | yes | +4 | yes |
| 17 | emergency_handoff_attempts (tenant_id) | tenants (tenant_id) | 181 | yes (registry) | +4 | no |
| 18 | emergency_handoff_attempts (tenant_id, episode_id) | emergency_handoffs (tenant_id, episode_id) | 204 | yes | +4 | yes |
| 19 | emergency_handoff_outbox (tenant_id) | tenants (tenant_id) | 209 | yes (registry) | +4 | no |
| 20 | emergency_handoff_outbox (tenant_id, attempt_id) | emergency_handoff_attempts (tenant_id, attempt_id) | 225 | yes | +4 | yes |
| 21 | emergency_handoff_permits (tenant_id) | tenants (tenant_id) | 230 | yes (registry) | +4 | no |
| 22 | emergency_handoff_permits (settings_version) | emergency_handoff_settings (version) | 240 | **no** | +2 | no |
| 23 | emergency_handoff_permits (tenant_id, attempt_id) | emergency_handoff_attempts (tenant_id, attempt_id) | 244 | yes | +4 | yes |
| 24 | emergency_handoffs (tenant_id, page_id) — `eh_episode_page_fkey` | pages (tenant_id, page_id) | 1824–1825 (`ALTER TABLE spine.emergency_handoffs ADD CONSTRAINT eh_episode_page_fkey` / ` FOREIGN KEY(tenant_id,page_id) REFERENCES spine.pages(tenant_id,page_id);`) | yes | +4 | yes |

**The tally:**
- Rows at +4: 22 (rows 1, 3–21, 23, 24), so 22 × 4 = **88**.
- Rows at +2: 2 (rows 2 and 22), so 2 × 2 = **4**. Only the referencing table has `tenant_id`, because the measured settings columns are `['version', 'provisional', 'settings']`.
- **88 + 4 = 92**, and 348 + 92 = 440.
- Of the 22, **7** go to `spine.tenants` (rows 1, 7, 9, 13, 17, 19, 21) and **15** are governed composite `(tenant_id, …)` edges (rows 3–6, 8, 10–12, 14–16, 18, 20, 23, 24). 7 + 15 = 22, and 35 + 15 = 50.
- The self-reference (row 3) puts all 4 triggers on one tenant-scoped table and counts +4, as measured.

**My enumeration reproduces 92 and 15 exactly; it differs from the maker's table in no count.** The row order and numbering differ from the maker's table; that is presentation only.

## 4. The prose, claim by claim, against 0127's bytes and the file's own entries

The two new entries, rendered and joined by `S/render.py` (the text between the unchanged head `(` and the unchanged old tail):

- Governed: `35 → 50 on 2026-09-29: 0127's governed emergency handoff added FIFTEEN tenancy-carrying edges, every one composite (tenant_id, …) per the law: emergency_handoff_artifacts→itself (replaces), →operators twice (ratifier, owner) and →graph_releases; emergency_handoff_heads→artifacts; emergency_handoff_revocations→artifacts twice (artifact, replacement) and →operators (revoker); emergency_handoffs→cards, →artifacts, →operators (owner) and →pages (`eh_episode_page_fkey`); emergency_handoff_attempts→emergency_handoffs; emergency_handoff_outbox→attempts; emergency_handoff_permits→attempts. Its other nine FKs are not counted here: seven tenant_id→tenants edges, one per new tenant-scoped table (the registry is the law's one exception), and two settings_version edges into the GLOBAL spine.emergency_handoff_settings, which has no tenant_id (0103's reason: an edge INTO a table with no tenant_id is not a tenancy-carrying edge). Before: ` — followed by the untouched `33 → 35 on 2026-09-15: 0124's …`.
- RI: `348 → 440 on 2026-09-29: 0127's governed emergency handoff added TWENTY-FOUR FKs from its seven new tenant-scoped tables. Twenty-two reach tenant-scoped tables, ×4 each = +88 — seven tenant_id→tenants, one per table (emergency_handoff_artifacts, _heads, _revocations, emergency_handoffs, _attempts, _outbox, _permits), and the fifteen composite (tenant_id, …) edges that move the governed-edge pin 35 → 50 — each RI ENABLE ALWAYS like all. Two — artifacts' and permits' settings_version→spine.emergency_handoff_settings(version) — add +2 each = +4, and not +4 each, for 0103's reason: the settings table is GLOBAL with no tenant_id, so only the REFERENCING side's two RI triggers are in this census. 88 + 4 = 92. Before: ` — followed by the untouched `336 → 348 on 2026-09-15: 0124's …`.

Each claim, with the 0127 bytes that back it:
- **Fifteen, every one composite (tenant_id, …).** The fifteen `FOREIGN KEY(tenant_id,…)` lines are 115, 116, 117, 118, 124, 137, 138, 139, 170, 171, 172, 204, 225, 244 and 1825. Each maps `tenant_id` onto the parent's `tenant_id` (the table in §3). The named edges map one to one:
  - artifacts→itself (replaces): 115, `FOREIGN KEY(tenant_id,replaces_artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id)`;
  - →operators twice (ratifier, owner): 116, 117;
  - →graph_releases: 118, `REFERENCES spine.graph_releases(tenant_id,release_id)`;
  - heads→artifacts: 124;
  - revocations→artifacts twice (artifact, replacement): 137, 138;
  - revocations→operators (revoker): 139;
  - emergency_handoffs→cards, →artifacts, →operators (owner): 170, 171, 172;
  - →pages: 1824–1825, whose constraint name is literally `eh_episode_page_fkey`;
  - attempts→emergency_handoffs: 204;
  - outbox→attempts: 225;
  - permits→attempts: 244.
  
  That is 15 by count. **True.**
- **Seven tenant_id→tenants, one per new tenant-scoped table.** Lines 94, 121, 127, 142, 181, 209 and 230 each read `tenant_id uuid … REFERENCES spine.tenants(tenant_id)`. They sit in the seven `CREATE TABLE`s at lines 93, 120, 126, 141, 180, 208 and 229 (artifacts, heads, revocations, emergency_handoffs, attempts, outbox, permits). The RI entry's parenthesised list names the same seven. **True.** "The registry is the law's one exception" restates the file's own docstring (`test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY`: "`spine.tenants` is the one exception and it is not a carve-out").
- **Two settings_version edges into the GLOBAL spine.emergency_handoff_settings, which has no tenant_id.** Lines 111 and 240 read `settings_version integer NOT NULL REFERENCES spine.emergency_handoff_settings(version),`, in artifacts and permits. The table's `CREATE TABLE` (line 80) declares `version`, `provisional` and `settings`, and the catalogue measured `['version', 'provisional', 'settings']`. "GLOBAL" matches the tree's own classification: `packages/spine/tests/test_migrations.py:57` and `db/apply_harness.py:69` both list `"spine.emergency_handoff_settings",  # PR83: fixed GLOBAL provisional version data only`. **True.** "Its other nine": 24 − 15 = 9 = 7 + 2. **True.**
- **"0103's reason".** The file's own earlier RI entry reads: "322 → 324 on 2026-08-17: 0103's notices_template_fkey … +2 and not +4 because only the REFERENCING side carries a tenant_id: spine.notice_templates is a GLOBAL release table with none, so its two RI triggers are outside this census. The governed-edge pin held at 32 for the same reason — an edge INTO a table with no tenant_id is not a tenancy-carrying edge." The governed entry's parenthesis quotes the last clause of that entry word for word. The RI entry's "+2 each … and not +4 each … only the REFERENCING side's two RI triggers are in this census" is the same reason, applied to the same shape. **True, and faithful to the file.**
- **Twenty-four FKs from its seven new tenant-scoped tables; 22 × 4 = +88; 2 × 2 = +4; 88 + 4 = 92; each RI ENABLE ALWAYS.** Measured in §3: `FKs added by 0127: 24`; `sum census over added FKs = 92`; `new census triggers not ENABLE ALWAYS: []`. **True.**
- **The fifteen composite edges move the governed-edge pin 35 → 50.** Measured in §3: `governed=35` at 0126 and `50` at 0127, 15 added. **True.**
- **Order and joiner (THE_HANDOFF §3.15).** In both rendered messages the new entry comes first, newest first, and ends with `Before: `, one of the file's own joiners (the file also uses "Was N since"). The old record follows it byte-exact (§2). Read joined from the top, each message is one sentence sequence. The sentences that announce each population needed no change:
  - the governed docstring's "the schema carries this many governed edges today" carries no figure;
  - "It asserted 12 while the schema carried 31" and "the old `>= 20` sat BELOW the 30" are history;
  - the RI message's closing "A migration that adds a foreign key to a tenant-scoped table moves this" stays true of 0127.

## 5. The pre-cure red, in the detached acceptance worktree

- State: `git -C "~/Work/.libration-platform-worktrees/acceptance-fa196756" rev-parse HEAD` → `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`, and `--abbrev-ref HEAD` → `HEAD` (detached).
- `git … status --porcelain | wc -l` → `0` before, and `GIT_OPTIONAL_LOCKS=0 git … status --porcelain | wc -l` → `0` after.
- My first `git status` there was run without `GIT_OPTIONAL_LOCKS=0`, so I checked the worktree's gitdir index afterwards. `ls -l -D … …/.git/worktrees/acceptance-fa196756/index` → mtime `2026-09-29 15:22:36`, against `date` → `2026-09-29 15:46:07`: unmodified.
- Command: `env -C "…/acceptance-fa196756" SPINE_TEST_WORKER=4658 python3 -B -m unittest -v packages.spine.tests.test_tenant_coherence > S/run4-acceptance-red.txt 2>&1; echo "exit=$?"` → `exit=1`. `-B` means no bytecode is written.
- The two `AssertionError` first lines (cut to 120 columns by `cut -c1-120`):
  ```
  AssertionError: 440 != 348 : the internal RI trigger count moved to 440 (336 → 348 on 2026-09-15: 0124's `spine.ai_
  AssertionError: 50 != 35 : the governed foreign-key count moved to 50 (33 → 35 on 2026-09-15: 0124's `spine.ai_pros
  ```
- Summary: `Ran 6 tests in 15.665s` / `FAILED (failures=2)`. The two FAILs are the census tests ("THE LAW WAS DERIVED AND THE WITNESS WAS NOT." and "THE CLOSURE HAD NO FLOOR…"), and the other four read `... ok`, including `test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY`. So 0127's edges obey the unchanged law at fa196756, and only the two counts are red.
- **Container note.** Run alone, `test_tenant_coherence` leaves its container running: its `tearDownClass` only closes the connection, and `db_util.stop_db()` is not called. `docker ps -a --filter name=spine-intake-test-pg-4658` → `5af3ed5f9337 spine-intake-test-pg-4658 Up 19 seconds`. I removed my own container by `db_util`'s protocol: `docker rm -f -v spine-intake-test-pg-4658` → `rm-exit=0`, after which the filter printed nothing. See A4.

## 6. Suite integrity and archmap

- `env -C "$WT" SPINE_TEST_WORKER=4658 python3 -B -m unittest packages.spine.tests.test_suite_integrity > S/run2-integrity.txt 2>&1; echo "integrity-exit=$?"` → `integrity-exit=0`, `Ran 6 tests in 30.652s` / `OK`. It starts no container: `grep -n 'start_db\|stop_db\|docker\|subprocess\|SPINE_TEST_WORKER'` finds only its AST check for `start_db`.
- `tools/archmap.py --check`: exit 1 at HEAD and exit 1 at fa196756, byte-identical output (§1). **Pre-existing; advisory (A1).**

## 7. The bypass question: does any check weaken, skip or acquire a bypass?

`self.assert*` calls per method, counted by `ast` over `git show <rev>:<path>` at fa196756 and at HEAD. The per-method map is identical for both modules (`identical-map: True`).

| method (test_tenant_coherence.py) | before | after |
|---|---|---|
| test_the_governed_set_is_NOT_VACUOUS | 1 (assertGreaterEqual) | 1 |
| test_the_CARD_EDGE_COROLLARY_holds_through_the_MAPPING | 2 (assertEqual, assertGreaterEqual) | 2 |
| test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY | 1 (assertEqual) | 1 |
| test_the_TENANCY_LAW_is_NOT_VACUOUS | 1 (assertEqual) | 1 |
| test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE | 3 (assertEqual, assertEqual, assertRaises) | 3 |
| test_the_law_REFUSES_a_cross_tenant_attach_LIVE | 2 (assertRaises, assertEqual) | 2 |

- The methods `setUpClass`, `tearDownClass` and `_governed_tables` hold 0 asserts, before and after.
- There are 0 skip calls and no skip decorators in either revision; the only decorators are `classmethod`.
- `test_rls_probe.py`: 7 methods with 1, 3, 3, 1 and 1 asserts on its test methods, identical at both revisions. The file is byte-identical (`diff --quiet` exit 0).
- The two changed asserts stay **exact `assertEqual`** pins. Only the expected integer moved, to the value the catalogue measures (§3). Neither is loosened to a floor or a range.
- The AST mask (§2) shows every query, predicate and negative (`assertRaises` on `ForeignKeyViolation`) is unchanged.
- The pin still bites: in §5 the same exact-equality assertion refused the old value at fa196756.
- **No check weakens, skips or acquires a bypass.**
- The new expected values admit no defect. Under the unchanged `…CARRIES_TENANCY` law (green at both revisions), every one of the 22 new edges into tenant-scoped tables carries NOT-NULL tenancy. Every new census trigger is `ENABLE ALWAYS` (`[]` non-`A`, §3).

## 8. Trailers

`git -C "$WT" log -1 --format=%B | git interpret-trailers --parse` →
```
Landing-Basis: founder 2026-09-29 · PR111 path-13 census reconciliation under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
- The four trailers form one contiguous paragraph.
- The body names the maker: `Maker: maker 4657 (Claude Opus 5.5), for the accountable hand.`
- It carries `Work manifest:` followed by `32	4	packages/spine/tests/test_tenant_coherence.py`, which equals the numstat.
- Subject: `test: move the tenant-coherence census anchors to the measured 0127 catalogue`, as briefed.
- The body's figures match my measurements: "35 and 348 through 0126, 50 and 440 after 0127; 0127 removes no FK and no census trigger, and all 92 new census triggers are ENABLE ALWAYS".
- The body's red line, "(440 != 348, 50 != 35; Ran 11, FAILED (failures=2))", is the maker's two-module run. The maker's own capture `4657/run1-red.txt` lines 57 and 59 read `Ran 11 tests in 42.804s` / `FAILED (failures=2)`. My §5 red was the single module the brief named (`Ran 6`), so I did not re-run test_rls_probe at fa196756 (see Could not verify).

## 9. Resource closure

- My container across all my runs: `spine-intake-test-pg-4658` only. It had five lifetimes:
  - the HEAD run, which started it twice (once per module); test_rls_probe's teardown removed it;
  - the failed measurement, removed by `finally`;
  - the good measurement, removed by `finally`;
  - the acceptance red, removed by my `docker rm -f -v`.
- Final `docker ps -a --filter name=spine-intake-test-pg-4658 --format '{{.ID}} {{.Names}}'` → nothing printed.
- Volumes: `docker volume ls -q | wc -l` → `7` before my first run and `8` at close. The machine-wide count moved because of other workers, not me:
  - At close, every volume created on 2026-09-29 has a live owner: `spine-intake-test-pg-85` (09:53:34Z), `spine-intake-test-pg-4654` (10:18:45Z) and `spine-intake-test-pg-4653` (10:19:01Z; it appeared between my `wc -l` and my per-volume listing, which is why that listing shows 9).
  - The four ownerless volumes were created 2026-09-09 to 2026-09-15, before today, so none is mine.
  - As the maker said: a machine-wide count shared with parallel workers is consistent with closure, not proof of it. The per-volume listing is my proof that I orphaned nothing.
- No other container was touched. `spine-intake-test-pg-85`, `-4653`, `-4654`, `-1019` and `-732` were only listed. No `pkill`. The maker's `spine-intake-test-pg-4657` is absent (filter printed nothing).
- No file was written in any worktree. `git -C "$WT" status --porcelain` → empty at the start. All my scratch is under `S` (`run1-head-green.txt`, `measure_0127.py`, `measure.txt`, `render.py`, `run2-integrity.txt`, `run3-archmap-head.txt`, `run4-acceptance-red.txt`, `run5-archmap-fa196756.txt`, this report).
- At close: `GIT_OPTIONAL_LOCKS=0 git -C "$WT" status --porcelain | wc -l` → `0`; `git -C "$WT" rev-parse HEAD` → `15f810a4355de3bca0f00bd31ee60158e22a5b17`.

## BLOCKING

**None.**

## Advisory

- **A1. `tools/archmap.py --check` is red, and it was red before this commit.** It exits 1 with byte-identical output at fa196756 (the full acceptance checkout) and at HEAD: committed `96 modules · 455 public symbols`, generated `97 modules · 474 public symbols` (§1, §6). This test-only change does not cause it. Regenerating `ARCHITECTURE_MAP.md` is outside path 13's scope, so the orchestrator must cure it at integration or dispatch it separately.
- **A2. Two slips in the maker's brief, both caught and disclosed by the maker.**
  - The port reads `11158 = 5501+4657`; the right value is `10158`, which is what `db_util` derives.
  - The trailer list was three lines where the harness's attribution instruction adds a fourth.
  - The maker kept the brief's three lines verbatim and contiguous and appended `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. By the source of `evals/check_landing.py:check_trailers`, only `Landing-Basis` is singular, so a second `Co-Authored-By` is not refused. I did not run the checker. Whether to keep the fourth line is the orchestrator's call; it is not a defect.
- **A3. A machine-wide volume count is no evidence of closure while other workers share the daemon.** It moved 7 → 8 during my run, and a ninth volume appeared seconds later. Every new volume belongs to another worker's live container (`-85`, `-4654`, `-4653`); the ownerless ones predate today (§9). A per-volume listing (created date plus owning container) is the proof that works.
- **A4. Running `packages.spine.tests.test_tenant_coherence` alone leaves its container running.** This is pre-existing behaviour, not introduced here. Its `tearDownClass` only closes the connection. In a two-module or full run, the next `start_db()` or test_rls_probe's teardown removes it. Alone, it persists with its PGDATA volume until someone runs `docker rm -f -v` on it (I did, for mine, §5).
  - The orchestrator should know this for any single-module acceptance run (for example the root-owned run at `acceptance-fa196756`).
  - It is not a change for this unit (path 13 is expectations and docs only).
- **A5. The pins are exact for 0127 as it stands at fa196756.** The maker's own caveat stands: if the parallel 0127 lanes (4652/4653) change 0127's foreign-key set before integration, these two pins go red again. That is by design; they bite. The two modules must be re-run at the integration tip, not taken from this door.
- **A6. The commit body's red line ("Ran 11, FAILED (failures=2)") is the maker's two-module run.** Its capture `4657/run1-red.txt:57,59` agrees. My independent red (§5) was the single module the door brief named: `Ran 6` / `FAILED (failures=2)`, with the same two assertion lines. There is no discrepancy; they are two different runs, and I state the split so nobody copies one figure as the other.

## Could not verify

- CI behaviour of the edited file: not run and not mine to run. Locally both modules pass on `Python 3.14.3`; CI installs 3.12, which is not the same oracle.
- `packages.spine.tests.test_rls_probe` at fa196756: I did not run it there, because the door brief named only `test_tenant_coherence` for the pre-cure run. I ran it at HEAD (green, in the 11). Its file and every migration are identical between the two revisions (§2, `diff --quiet` exit 0), so its fa196756 outcome is **inferred, not measured**.
- The `Landing-Basis: founder 2026-09-29 · …` declaration is copied verbatim from the orchestrator's brief. Whether the founder's word stands behind it on that date is not something I can observe. I did not run `evals/check_landing.py`; §1's statement about it comes from reading source.
- The maker's statements about its own conduct (that it did not read the root discovery capture `…/incumbent-census-fa196756-20260929/`) and about its effort setting.
- That no other lane changes 0127's foreign-key set before this commit is integrated (A5).

SAFE
