*Saved verbatim by the orchestrating hand from worker 5069's SubagentHandback message (DOOR-AC9-b, the fresh ruling-64(b) and ruling-123 door over AC-9 at ac0ad9b36; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:46 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: its A1 says no ordinary door has signed the round-2 bytes; door 5059's round 2 (floors/DOOR-AC9-a-r2-5059.md, SAFE at 01:31:10 IST) did sign exactly those bytes, so ruling 123's first gate is met by that report.*

# DOOR 5069: the ruling-64(b) and ruling-123 bypass door over AC-9 (maker 5024, `a2eed0dfb..ac0ad9b36`). Report-only.

## What I measured on opening

- **Clock (`date`):** started 01:24:38 IST, finished 01:42:57 IST, 2026-10-12.
- **W at the start:** HEAD `ac0ad9b360e3463061ed840da6facce329066112`, branch `claude/ac9-bitemporal-5024`. `status --porcelain` printed 0 lines. `--ignored --untracked-files=all` printed 70 lines, all `.pyc` (`grep -v '\.pyc$'` printed nothing). I saved that list so I could compare it at the end.
- **H:** HEAD `a2eed0dfb`, which is `main`. Porcelain shows the hand's five entries (with `--ignored`, 6 lines). I saved that too.
- **Docker:** 29.8.2. Containers named 5069 at the start: 0.
- **The export:** `git -C W archive -o <S>/tip.tar ac0ad9b36 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` exited 0, and `tar -xf` exited 0. It holds 1,758 files.
  - A grep of the archive's names for walled paths, `DOSSIER`, `crucible/ANSWERS` or `.env` found **0**. I opened no walled path.
- **I read whole:** the three reports (M-AC9-5024, its round 2, DOOR-AC9-a-5059), THE_HANDOFF §8 and §8.8, ruling 123 (`RULINGS_2026-09-30.md:15`), and rulings 64 and 89 (`RULINGS_2026-09-24.md:78`, `:989`).
- **Slips (mine, disclosed):**
  - (a) I built the base and round-1 comparison trees with `git archive … | tar -xf -`, so the pipe hid archive's exit status. The file counts match `git ls-tree`: base 306 = 306, round 1 179 = 179.
  - (b) The control with round 1's contract (item 2) was piped through `tail -1`, so its exit status was hidden. The printed `Refused` line is the evidence.
  - (c) One zsh `echo ======` misparsed, because zsh expands `=`. I re-ran the comparison.
  - (d) One attempt under `python3 -I` could not import psycopg, because `-I` disables the user site. I re-ran it under `-P`.
  - (e) **The working directory.** Each module ran through a six-line runner (`scripts/run_mod.py`). It does `os.chdir` to an empty directory in my scratchpad, then `runpy.run_module('unittest')` with the argument `packages.spine.tests.<module>`. The environment is the brief's exactly: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5069 PYTHONPATH=<export> python3 -P`. I moved the working directory off H on purpose. I confirmed that `db_util`, `as_of` and `REPO` all resolve inside the export.
  - (f) To separate an environment failure (item 6), I put a git index over a second copy of the export inside my scratchpad (`git init` + `git add -A`; hooks disabled, nothing committed).
- **No `cd` anywhere, and no shell variable named `path`.**

## Items

**1. Every existing checker the delta touches, and whether any weakens, skips or gains a bypass.**

`git log --oneline a2eed0dfb..ac0ad9b36` lists seven linear commits, each with one parent: `acd38e947`, `6eb0ed4d8`, `9aaaaf2d4`, `e386bd203`, `1c2c3cecb`, `ce4a181fa`, `ac0ad9b36`.

`git diff --name-status a2eed0dfb..ac0ad9b36 -- packages/spine/tests evals tools scripts .github db` printed:
- `A db/migrations/0129_one_live_window_per_membership.sql`
- `A packages/spine/tests/test_ac9_bitemporal.py`
- `M packages/spine/tests/test_journey_5_verifier_establishes.py`
- `M tools/stranger_sources.json`

Nothing changes under `evals/`, `scripts/` or `.github/`. Whole numstat: ARCHITECTURE_MAP.md +14 −3, 0129 +75, CHECKER_CHANGES.md +18 −0, as_of.py +153, test_ac9_bitemporal.py +510, journey 5 **+10 −0 against main** (the +10 −6 is round 2's, `e386bd203..ac0ad9b36`), stranger_sources.json +1 −1.

I compared assertion multisets with a syntax-tree script (`ast.walk` over each `def test*`; calls named `assert*`/`fail*` plus `assert` statements, keyed by `ast.unparse`; markers are skip or expectedFailure decorators, `skipTest` calls and `raise SkipTest`). It ran over every `test*.py` in `packages/spine/tests`, for base→tip, base→round 1 and round 1→tip.

- **Definition of the count:** 155 = the union of `test*.py` names, 154 at base plus 1 added.
- **The split:** 153 byte-identical + 1 changed + 1 added = 155.

| module | tests before → after | assertion calls before → after | removed | added | markers before → after | code apart from docstrings |
|---|---|---|---|---|---|---|
| test_journey_5_verifier_establishes (base→tip, base→r1, r1→tip) | 1 → 1 | 36 → 36 | 0 | 0 | 0 → 0 | **identical** (AST equal with docstrings stripped) |
| test_ac9_bitemporal (new; r1→tip) | — → 7 | — → 15 | — | 15 | — → 0 | r1→tip identical (docstring only) |
| the other 153 test modules | unchanged | unchanged | 0 | 0 | unchanged | byte-identical |

New module, per test: the 23P01 leg 3 (2 assertEqual, 1 assertRaises), superseded-first 0, adjacent 0, 24 probes 4, later-seq/earlier-stamp 2, nothing-sealed 1, 1,000 histories 5. The two zero-assertion tests are admission witnesses: if the database refuses, the test errors.

**Journey 5's original bullet lines are byte-identical.**
- `sed -n '38,42p'` hashes the same on main and tip: `3f0ff0ca1809242b…` both times.
- **The tip with lines 43–52 deleted, compared by `cmp` to main's file, exits 0.** So the whole main→tip change is a 10-line insert.
- The insert sits inside the **module** docstring (lines 1–92), not in any test's description.
- No checker reads that docstring: `CAPABILITY_LEDGER.md` names no `test_journey_5…::` symbol (count 0), and no `LEGS NOT WALKED` reader exists outside the journeys.

**The other inputs to existing checkers, before and after:**

| checker | its input in the delta | before → after | weakened, skipped or bypassed? |
|---|---|---|---|
| `tools/stranger.py::check_source` (also called by `test_stranger`) | `tools/stranger_sources.json` | 14 files bound → 14; `required_ids` 6 → 6; `reviewed_base` unchanged; 1 digest line moved, to the file's own sha256 | No. It still binds all 14 files to exact bytes, and refuses main's and round 1's contract over the tip's bytes (item 2). |
| the register | `exchange/CHECKER_CHANGES.md` | +18 −0 against main; round 2 +1 −0 | No. Append-only: 0 removed lines. |
| `test_migrations` anchors | 0129 | files 128 → 129; ALWAYS 106 → 106; RLS 64 → 64 (0129 adds 0 and 0) | No. The asserted anchors are unmoved. |
| `test_schema_immutability`, `db_util` apply | 0129 | comment-stripped statements: `BEGIN`, `CREATE EXTENSION IF NOT EXISTS btree_gist`, `ADD CONSTRAINT … EXCLUDE`, `COMMENT ON CONSTRAINT`, the `schema_migrations` insert, `COMMIT` | No. Regex for DISABLE, DROP, NO FORCE, ALTER POLICY, replication_role, SECURITY DEFINER, GRANT, REVOKE, TRIGGER → `[]`. Round 2's 0129 change is comment-only: stripped SQL is equal apart from blank lines (whitespace-split equal; non-blank lines equal). |
| `test_tenancy_guard`, teeth one and two | new `store/as_of.py` | swept as a subject: `True`; hits `[]`; `UNSCOPED_STATEMENT_EXEMPT` is `{}`; `EXEMPT` does not name it | No (item 5). |
| archmap | ARCHITECTURE_MAP.md | regenerated | Not run by me (see Could not verify). |

**2. The two digests and `check_source`.**
- `git show e386bd203:…journey_5… | shasum -a 256` → `fe490f7efb88faadbcb83b649075594cb4fe307c70341a20cc7c47fba906e93a`. The line in `e386bd203:tools/stranger_sources.json` is the same digest.
- At `ac0ad9b36` the file hashes `c2b50bc12b4767aaa63e4373c061238fa6f6f5e7cfb5d8139a317872a3264860`, and the contract line says exactly that.
- Main's file hashes `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c`, and so does main's line.
- `git diff a2eed0dfb..ac0ad9b36 -- tools/stranger_sources.json` is that one line, `f81a…` → `c2b5…`.
- `git diff --stat a2eed0dfb..ac0ad9b36` over the other 13 bound files printed nothing.

I ran `check_source` through `scripts/cs.py`, which loads `tools/stranger.py` from the root, asserts that `capture` imported from that root, and calls `check_source(root)`.
- **Main's contract** over a copy of the export (`diff -rq` against the export shows only the contract differs): `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py`, **exit=1**.
- **The tip's own contract** on the export: `check_source: the contract holds; 14 files bound; root tip`, **exit=0**.
- **Round 1's contract** (`fe49…`) over the tip's bytes (my extra control): `…Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py`. The binding matches the tip's bytes exactly, not the bytes door 5059 signed.

**3. Ruling 123's five conditions against entry 32.**

The heading, verbatim, at `CHECKER_CHANGES.md:727` on the tip: `## 32 (provisional) · 2026-10-11 — journey 5's as-of bullet carries a dated correction, and the named replay re-binds the file (AC-9; rulings 64, 89 and 123; PR-187 (1))`.

The ruling's offered text: "It lands by the hand when the changed file was signed by an ordinary door AND a second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answers NO in writing; one digest per changed file, the refusal recorded first, a register entry, a revert path, your digest." The two doors are the gate. The five conditions are (i) one digest per changed file, (ii) the refusal recorded first, (iii) a register entry, (iv) a revert path, (v) his digest.

What each sentence of the entry carries:
- **The italic provenance line** ("Written by maker 5024 … the number is provisional … None of these sentences is the founder's."): provenance; no condition.
- **"What changed"** (round 1): (i) for the first digest, "nothing else in the contract moves". It also answers the preamble's *what changed*.
- **"Each changed assertion, verbatim: none."**: evidence for the second door's *weaken* question. Confirmed in item 1.
- **"Why"**: the preamble's *why* (PR-187 (1)).
- **"Ruling 123 — its five conditions"**: the maker numbers the two doors as 1 and 2 (both OWED), (i) as its 3, (ii) as its 4 (19:32:35), and points (iii), (iv) and (v) at the rest of the entry as its 5. All seven elements are present; only the numbering differs from mine.
- **"Revert"**: (iv) for round 1 (revert the fourth commit).
- **"Doors owed"**: the gate.
- **"Digest: the next digest after the landing."**: (v).
- **The appended bullet (2026-10-12):**
  - (i) for the second digest, `fe49…` → `c2b5…`, "and nothing else";
  - (ii): refusal at 01:11:26, before the digest moved, then "the contract holds" at 01:11:34;
  - the gate: both doors OWED for these bytes;
  - (iv): revert the seventh commit;
  - *why*: door 5059's A9.

Where each condition stands at the tip:
- **Gate, the ordinary door: UNMET for these bytes.** Door 5059 signed `fe49…` at `e386bd203`, not `c2b5…`. The entry says so itself.
- **Gate, the second door: this report, by door 5069. The answer is NO.**
- **(i) MET.** One file, one line, equal to the file's sha256.
- **(ii) MET on the record.** The maker's timestamps are its own claims. I reproduced the refusal itself (item 2). The recorded refusal (01:11:26) comes before this NO (about 01:43).
- **(iii) MET, provisionally.** The number is taken at landing. No door is named by report path yet (A3).
- **(iv) MET, but split across two bullets** (A2).
- **(v) UNMET until after landing, by construction.** Ruling 64(d) makes the digest after-the-fact.

The preamble (`:3`) asks for what changed, why, the doors, the revert command and the digest. The entry carries all five headings. The doors appear as OWED, without report paths.

**4. Migration 0129.**
- **RECHECK-4's last line:** `git show "e884b36e9:…/as-of-valid-time-PLAN-DOOR-4701/RECHECK-4-REPORT.md" | tail -1` → `SAFE`. It opens "door 4701 (the as-of plan v5, round 5)".
- **RECHECK-3's last line:** `REFUSED`. It opens "door 4701 (the as-of plan v4, round 4)".
- **Ancestry:** `git merge-base --is-ancestor e884b36e9 main; echo $?` → `1`.
- PR-183's heading sits at `main:exchange/PRESUMED_RULINGS.md:1872` and ends "plan v5".
- `e884b36e9` holds `…/as-of-valid-time-PLAN-INV-4693/PLAN-V5.md`.
- **The corrected header (`0129:8–14`) states all three facts truly.**

**The database drive.** I called `db_util.start_db()` from the export with worker 5069 (container `spine-intake-test-pg-5069`, port 10570). It applied 129 migrations, the last being 0129. Every write was in one transaction, rolled back.
- `schema_migrations` has one row for `0129` (`[('0129', 1)]`), and 0129 is the top version.
- `btree_gist` is 1.8.
- The constraint reads `EXCLUDE USING gist (tenant_id WITH =, member_ref WITH =, entity_ref WITH =, relation WITH =, source WITH =, tstzrange(valid_from, valid_to, '[)'::text) WITH &&) WHERE ((superseded_at IS NULL))`.
- **The 23P01 leg:** `ExclusionViolation sqlstate 23P01 constraint memberships_one_live_window_per_source`.
- **The adjacent leg** (`[a,b)` then `[b,)`): admitted, two rows.
- 3 rows existed inside the transaction and 0 after the rollback. `stop_db` was called.

**The anchors**, by `test_migrations`' own expression (`strip_comments` over `db/migrations/*.sql`, its two regexes), measured on the export: **129 files** (also 129 by `[0-9]*.sql`), the last `0129_one_live_window_per_membership.sql`; **ALWAYS 106, RLS 64**; 0129 contributes 0 and 0. On main the same script gives 128 files, ALWAYS 106, RLS 64. The test asserts 106 and 64 (`test_migrations.py:1730–1737`).

**5. The as-of reader, `store/as_of.py`.**
- **No path admits a fact recorded after T.** `:125` filters `e["recorded_at"] <= recorded_at` first. The corrections map (`:127–131`) and the ranking (`:134–138`) read only that filtered list.
- **No path exempts a card.** The id must parse as a UUID, otherwise `LookupError` (`:97–100`). A card with no rows also raises `LookupError` (`:106–107`).
- **No path exempts a field.** `FIELDS` is routing only (`:69`). Other literals are out of scope; nothing bypasses anything.
- **No path exempts a tenant.** `card_events` always calls `assert_session_tenant(cur, tenant_id)` (`:102`), then runs `WHERE tenant_id = %s AND card_id = %s` (`:89`).
- **Is the tenant predicate the only guard?** There are three:
  - the session guard, which refuses an unset, malformed or mismatched `app.tenant_id` (`tenancy.py:78–123`);
  - the predicate;
  - FORCE row-level security with the `tenant_isolation` policy on `spine.events` (`0002:131–133`).
- **Two of the three do not bind in every case.** `test_tenancy_guard`'s own docstring says the shipped role bypasses row-level security. The session guard passes whenever the session's tenant equals the tenant asked for. So for **a card id belonging to another tenant, asked under a matching session tenant, on the bypassing role, the predicate is the only guard.**
- **Tooth two holds the predicate with no exemption.** I fed `as_of.py`'s source to `test_tenancy_guard._unscoped_statements`:
  - the tip's source → `[]`;
  - the same source with the predicate removed, in memory only → `[('events', 'SELECT event_id, seq, literal, payload, recorded_at FROM spine.events WHERE card_id = %s O')]`.
- `as_of()` is pure and trusts the rows it is handed. Its only importer today is the test (A4).

**6. Modules, run once each from the export, one per call, worker 5069.**

| module | start | result |
|---|---|---|
| test_ac9_bitemporal | 01:33:33 | `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4318, 'retracted': 18, 'none': 688}); sealed in 81.6s, 92.3s in all` / `Ran 7 tests in 135.090s` / `OK` |
| test_journey_5_verifier_establishes | 01:36:03 | `Ran 1 test in 33.208s` / `OK` |
| test_migrations | 01:36:43 | `Ran 10 tests in 0.575s` / `OK` |
| test_suite_integrity | 01:36:49 | `Ran 6 tests in 49.571s` / `OK` |
| test_tenancy_guard | 01:37:44 | `Ran 11 tests in 23.578s` / `OK` |
| test_capability_ledger (the export as archived) | 01:38:14 | `Ran 3 tests in 0.476s` / **`FAILED (failures=4)`** (cause below) |
| test_capability_ledger (the same bytes with a git index) | 01:39:14 | `Ran 3 tests in 0.782s` / `OK` |
| test_schema_immutability | 01:39:24 | `Ran 5 tests in 31.308s` / `OK` |

**Why the ledger test failed in the export.** It runs `git -C REPO ls-files -z` (`test_capability_ledger.py:331`), and the export is not a repository (`git rev-parse` → `fatal: not a git repository`). So all 321 refusals say "is not a tracked file", plus "GREEN evidence shows no green run" for rows whose evidence it then cannot read. The first path it names, `evidence/doors/u11e-terminal-organ-2026-09-24/DOOR-4470.md`, **is** tracked at `ac0ad9b36` (`git ls-tree`) and is present in the export. With an index over the same 1,758 files it is green. **This failure comes from the method, not the delta.** None of the six other modules calls git, and no output contains "skip".

**7. Close.**
- **W:** HEAD `ac0ad9b360e3463061ed840da6facce329066112`, porcelain 0 lines. The ignored-and-untracked list `cmp`s equal to the opening list (rc 0; 70 `.pyc`).
- **H:** HEAD `a2eed0dfb`; `status --porcelain --ignored` `cmp`s equal to the opening (rc 0).
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5069` → **0**.
- **Deleted:** the export, its tar, the planted copy, the indexed copy, the base and round-1 trees, and the neutral directory.
- **Left in `<scratchpad>/5069/`:** only my scripts, the module output files and the porcelain snapshots.

## BLOCKING

**None.**

## Advisory

- **A1. Ruling 123's gate is not yet met for the bytes now bound.** The contract binds `c2b5…`, and no ordinary door has signed those bytes; door 5059 signed `fe49…`.
  - This door has read every changed byte. The main→tip change is a 10-line insert into the module docstring, with the code identical by AST. That is why my answer to the bypass question is NO.
  - But the ruling's first gate, "the changed file was signed by an ordinary door", is a separate condition, and the entry rightly marks it OWED.
  - The re-binding lands only after that door signs. His digest follows the landing.
- **A2. Entry 32's revert path is split across two bullets.**
  - The round-1 bullet says revert "the branch's fourth commit". At the tip that alone no longer reverts cleanly, because the seventh commit replaced the same lines and the same digest.
  - The appended bullet says revert the seventh.
  - The whole path back to main's binding is the seventh, then the fourth, newest first. It should be written once.
  - Commit ordinals like "fourth" and "seventh" go stale if integration squashes or re-cuts the commits.
- **A3. Entry 32 names no door by report path.** Ruling 64(c) asks for "the three doors by report path". At landing the entry should name door 5059's report, the round-2 ordinary door's report and this report, and take its number.
  - The maker's "five conditions" numbering (doors as 1 and 2; register, revert and digest folded into 5) differs from the ruling's list. Every element is present, so this is only a mapping note.
- **A4. `as_of()` trusts the rows it is handed.** Tenant safety lives entirely in `card_events`, and on the bypassing role the predicate is the one guard against a cross-tenant card id (item 5).
  - Today the only importer is the test, and tooth two holds the predicate with no exemption.
  - A future caller that builds rows another way inherits none of that.
- **A5. A method note for future door briefs.** `test_capability_ledger` cannot pass in a `git archive` export: `git ls-files` sees no repository and refuses 321 times. Run it in a tree that has an index, or expect this red.

## Could not verify

- CI (Linux, Python 3.12), the full oracle and the shards. Not run, because the brief forbids it. My runs used local Python 3.14 on Docker Desktop.
- The maker's refusal moments (19:32:35 and 01:11:26 IST). I reproduced the refusal itself, not when it happened.
- The ordinary door on round 2's bytes. It is owed by another door, not by me.
- `tools/archmap.py --check`, `test_archmap`, `test_stranger` and `test_fictional_register`. They are not in my list, so I did not run them. The maker and door 5059 report archmap green.
- The 57 modules that write memberships, under 0129. Door 5059 ran them at round 1. Round 2 changes 0129 only in comments, so I did not re-run them.
- Row-level security on `spine.events` under a role that does not bypass it, for `as_of`. I read the policy; I did not drive it.
- A checker that reads the changed files under a name my grep (`stranger_sources|CHECKER_CHANGES|ARCHITECTURE_MAP`) misses.
- The sealed lane's 8×4 strata and its fixed 24 probes. They are walled and I did not open them.
- His digest, which by construction comes after the landing.

NO
SAFE
