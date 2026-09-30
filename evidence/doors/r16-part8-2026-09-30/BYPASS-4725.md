*Saved by the orchestrator from bypass door 4725 (L8's guard re-pins and instrument changes)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4725: L8's guard re-pins and the commits that touch instruments (`76ba356a..5d5a58eb` of `codex/governed-handoff-root-r3`)

## Basis
- **Who and how.** I am door 4725, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined and cannot see which setting served.
  - I built none of what I judge. I spawned no agent, pushed nothing, used no network and no `gh`, and wrote only under `S/4725/`.
  - W2, C, P and S mean what the brief says. I spell out no path that carries the account name.
- **Clock.** I started at 14:24:12 IST and ended at 14:48:52 IST, both read from `date`.
- **What was judged.** `git rev-parse codex/governed-handoff-root-r3` gives `5d5a58eb67cd1eb641eaf392bc9394c57ee19d3a`, which equals the brief's tip.
  - `76ba356a..5d5a58eb` holds 71 commits and 0 merges.
  - Numbered from `ac26388c`, they are #89–#159. #158 and #159 are the two ruling-147 web commits that L6 already landed.
- **Where I ran.**
  - W2's `.git` points into the shared common directory, so I added my own detached worktree `S/4725/wt` at the tip from that object store. I ran it through `git -C` on the orchestrator's worktree, never from W2.
  - I moved it only with `checkout --detach` and removed it at the end.
  - All runs used worker 4725: container `spine-intake-test-pg-4725`, port 10226, one run at a time.
  - Every run went through `S/4725/run.sh`, which records unittest's own exit status (never a pipe's) and prints HEAD and a dirty count first.
  - Toolchain: Python 3.14.3 and psycopg 3.3.4 (CI pins 3.12).
- **What I read before any command.** The brief whole; THE_HANDOFF §8 and its index; the register `exchange/CHECKER_CHANGES.md` on `origin/main` (`76453f0d`, entries 1–16, 306 lines); door 4708's report whole; bypass doors 4704 and 4712 whole; doors 4711 and 4719 whole; maker 4706's drafted entry and 4717's words hand-back; the two prepared drafts in P (`stranger-rebinding-…`, `living-loop-element-…`). I also read the verdicts and heads of doors 4645 (instrument source bypass and CB-BF1 cure), 4651, 4654, 4655, 4658, 4661, 4665, 4674 and 4675.
- **The list, re-derived.** I ran `git log --numstat 76ba356a..5d5a58eb -- packages/spine/tests evals tools db/apply_harness.py .github`.
  - Every commit the brief lists is present with the numstat it gives.
  - **The brief omits:**
    - **#97 `7568bc4f`**, which carries the whole `db/apply_harness.py` change (`101 2`) and `test_migrations.py` `11 0` (the `GLOBAL_TABLES` entry, `ALLOWED_WEAKENINGS["0127"]` and the `KNOWN_WIDENINGS` tuple);
    - **#141 `419912b4`**, `test_living_loop.py` `1 1`, which it names only inside the #148 item;
    - edits to in-range lines of the two modules this range creates, which are not on `main` at `76ba356a` (`cat-file -e` says NO for both): `40655db4`, `7acd5fd6`, `bbca550c`, `21413ccc`, `9887e5b5`, `a2a0b71e`, `0425c9f9`, `710a5c1b`;
    - the overlay-release additions `710a5c1b`, `1c49eeeb` and `8e9a12da`;
    - L6's web witness `8e736a1b` (`Ledger.test.tsx` `17 0`).
- **Incumbent instruments.** Of the files the range changes, these existed at `76ba356a`: `test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_human_act_actor`, `test_living_loop`, `test_overlay_release`, `db/apply_harness.py` and `tools/stranger_sources.json`.
  - AST comparison with docstrings stripped (`S/4725/astcmp.py`), base against tip:
    - no incumbent method or name is removed and none is duplicated or shadowed;
    - the only items that differ are the ones judged below;
    - `test_overlay_release` gains 15 items and changes 0.

## The re-pins, one by one
The rules are quoted from the test files. My measurements use each tree's own rule (`S/4725/measure_mig.py` and `census.py`; the second pulls the SQL out of the test file by AST). Migrations 0001–0126 are byte-unchanged over the range: `git diff --stat 76ba356a 5d5a58eb -- db/migrations` lists only `0127 … 2011 +`.

| Commit | Pin | Old → new | The test's own rule | Mine at `76ba356a` / tip | What the range adds | Admits beyond the range? |
|---|---|---|---|---|---|---|
| #110 `fa196756`, #111 `f1ad1d30` | ENABLE ALWAYS anchor | 67 → 103 → 104 | `sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE)) for s in stripped)`, `stripped = [strip_comments(p.read_text()) for p in MIGRATIONS]` | 67 / 104. At `fa196756` 103 (0127: 36); at `f1ad1d30` 104 (0127: 37) | 0127's 37 literal `ALTER TABLE … ENABLE ALWAYS TRIGGER` statements, 37 distinct pairs. Every trigger they name is created in 0127 itself; the 37th is `zz_eh_episode_mirrors` (#111). 0127 has 0 bare `ENABLE TRIGGER`, 0 `session_replication_role`, 0 `SECURITY DEFINER` | Nothing |
| #110 | ENABLE RLS anchor | 56 → 63 | `re.findall(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", s, re.IGNORECASE)`, same sum | 56 / 63 (0127: 7) | The seven tenant-scoped 0127 tables; `emergency_handoff_settings` has none | Nothing |
| #114 `1eb8a901` | governed FK count | 35 → 50 | FKs (`contype = 'f'`, non-system schemas) whose referenced table has a live `tenant_id` "AND NOT (fn.nspname = 'spine' AND f.relname = 'tenants')" | 35 / 50. Rows only at base: 0. Added: 15 | The 15 composite FKs the message lists (artifacts ×4, heads, revocations ×3, emergency_handoffs ×4 including `eh_episode_page_fkey`, attempts, outbox, permits), all on 0127 tables | Nothing |
| #114 | internal RI trigger count | 348 → 440 | `tg.tgisinternal` on tables in non-system schemas carrying `tenant_id` | 348 / 440. Soft 0 at both. Only at base: 0. Added: 92 | 24 FKs: 22 × 4 + 2 × 2 (the two into the global settings table). By table: 64 on the seven 0127 tables; on referenced incumbents, tenants 14, operators 8, cards 2, graph_releases 2, pages 2 | Nothing |
| #118 `f5c4a84d` | surface total | 76 → 84 | `_surfaces`: `c.relkind IN ('r','v','m','p')` in non-system schemas | Base test green at base (`Ran 1 test in 15.554s` `OK`); tip green | 0127's 8 `CREATE TABLE`; 0 views or matviews, 0 `GRANT`, 0 `CREATE ROLE` | Nothing |
| #97 `7568bc4f` | `ALLOWED_WEAKENINGS["0127"]` (new) | none → `["DROP CONSTRAINT", "DROP CONSTRAINT"]` | Ordered list equality, `found == allowed`, over `_WEAKENING.findall(strip_comments(…))` | Base: no 0127. Tip: exactly the two, `events.card_scope` and `pages_subject_kind_check` | `card_scope`: removing the one new arm gives 0120's statement byte-for-byte (`S/4725/cardscope.py`: `True`). The new arm admits card-free only `'emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'` with `payload ? 'scope'`, and a new `eh_artifact_event_shape` CHECK refuses them on a card. Pages: 0121's three words plus `'emergency_handoff'` | Nothing |
| #97 | `KNOWN_WIDENINGS` | + `("0127", "spine.pages.subject_kind", "0121", ("emergency_handoff",))` | The walk's set equals `KNOWN_WIDENINGS`, and the added word appears whole-word in the authorization comment | Walk 8 = set / walk 9 = set | That one widening | Nothing |
| #97 | `GLOBAL_TABLES` (test) and `GLOBALS` (harness) | + `spine.emergency_handoff_settings` | L1/L2 and the harness's catalog and policy checks skip listed names | Base rules on the tip corpus: 4 offenders, all this table (no `tenant_id`, no ENABLE, no FORCE, no policy). Tip: 0 | A table that can hold exactly one row: `version integer PRIMARY KEY CHECK (version = 1)`, `CHECK (provisional)`, and `eh_settings_shape CHECK (settings = '<one fixed 14-key JSON>'::jsonb …)`. `eh_settings_immutable` is ENABLE ALWAYS | Nothing: no tenant or person row is representable |
| #125 `86a30ffa` | `HUMAN_ACTOR_SITES` | + `"triage/handoff.py": (2, (artifact_ratified, artifact_revoked))` | AST count of `ast.Constant == "human"` per production module, `found == {k: v[0] …}`; each listed literal in `HUMAN_ACT_LITERALS \| MIXED_ACTOR_LITERALS` | Tip: tooth two green (count 2). Base: the module does not exist | The #104 organ's two reader mentions. #104 also adds both literals to `fold.HUMAN_ACT_LITERALS`, a strengthening | Nothing (see the plant below) |
| #141 `419912b4` | living loop `stopped_before` | + `"emergency_handoff"` first | Exact list equality | See the cross-runs | #139's organ, first in the beat | Nothing: stricter |
| #148 `99b3b45b` | `stranger_sources.json` | `04402b91…` → `2ad86c75…` (1 of 14) | `check_source()`: sha256 of each bound file equals the contract | Tip contract: `PASSED: files bound = 14`. The tip file's sha256 is `2ad86c75…41c8d6` | Of the 14 bound files only `test_living_loop.py` changes over the range (`diff --stat`: 1 file, 1/1). Its blob `4d208c1f` is identical at `419912b4`, `276fde73`, `0425c9f9`, `99b3b45b` and the tip | Nothing |
| #118 (canon) | ARCHITECTURE.md literal table, read by the unchanged `test_assignment_words` | 89 → 92 parsed | The table is parsed and compared with `spine.event_literals` "SET-EQUAL … BOTH ways" | 89 / 92 by the test's own parser (`S/4725/canon_parse.py`) | Exactly the three literals 0127 inserts. #126 moves 0 parsed literals | Nothing |

**Cross-runs: each file from `76ba356a` over the tip's tree, crosswise, and each at its own tree.**
- **`test_migrations`**
  - At the base and at the tip: `Ran 10 tests in 0.338s` / `OK` and `Ran 10 tests in 0.413s` / `OK`.
  - **Base test over the tip:** `FAILED (failures=4)`.
    - `AssertionError: 104 != 67 : the ENABLE ALWAYS TRIGGER anchor moved…`
    - the widening set;
    - `Lists differ: ['DROP CONSTRAINT', 'DROP CONSTRAINT'] != []`
    - `0127_governed_emergency_handoff.sql: L1 — spine.emergency_handoff_settings lacks tenant_id and is not an enumerated global`
  - **Tip test over the base:** `FAILED (failures=3)`: `67 != 104`, the widening set, and `Lists differ: [] != ['eh_artifact_event_shape']` (the cited-probe guard).
- **`test_tenant_coherence`** (the two census methods)
  - Base test over the tip: `50 != 35` and `440 != 348`; `Ran 2 tests in 15.490s` / `FAILED (failures=2)`.
  - Tip test over the base: `35 != 50` and `348 != 440`; `FAILED (failures=2)`.
- **`test_access_matrix`**
  - The tip module plus `test_assignment_words`: `Ran 11 tests in 30.860s` / `OK`.
  - Base test and base canon over the tip: `84 != 76`, and `canon/store drift — only in DB: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked', 'redirect.handoff_progress']`; `FAILED (failures=2)`.
  - Tip test over the base: `76 != 84`.
- **`test_human_act_actor`**
  - At the tip: `Ran 10 tests in 16.289s` / `OK`.
  - Base test over the tip: `KeyError: 'emergency_handoff.artifact_ratified'` (ERROR), and tooth two FAIL on the unlisted `triage/handoff.py`; `FAILED (failures=1, errors=1)`.
  - Tip test over the base: `ModuleNotFoundError: No module named 'packages.spine.triage.handoff'`. It cannot run there.
- **`test_living_loop`** (the stop-law method)
  - At the tip: `OK`.
  - Base test over the tip: `Lists differ: ['emergency_handoff', 'understanding', 'lif[91 chars]age'] != ['understanding', 'lifecycle', 'dispatch', [70 chars]age']`.
  - Tip test over the base: the reverse.
  - Both `FAILED (failures=1)`.
- **`test_overlay_release`**, base file over the tip: `Ran 8 tests in 15.810s` / `OK`. The incumbents are untouched by the additions.
- **The contract.** With the base contract written over the tip's: `REFUSED: Refused source differs from reviewed contract: packages/spine/tests/test_living_loop.py`, rc 3.

Every moved pin refuses the other end's count. Every move equals, element by element, what 0127 and the #104/#139 product add.

## The changed assertions
- **`d5ddb3f4` (#117), the replay witness's bound: a correction of a statistical tail, not a weakening.**
  - `for attempt in range(60)` became `range(100)`; nothing else in logic changed.
  - On every attempt the loop asserts that the first response equals the stored `isoformat()` and the replay equals the first. It returns once a nonzero instant ending in zero is covered, and otherwise `self.fail('bound reached: …')`.
  - **Under the defect the witness is red with certainty at any bound:** either the first trailing-zero attempt mismatches, or the bound is reached. The bound decides only how often a correct product is falsely red: about 0.0018 at 60 (0.9**60) and about 2.7e-5 at 100 (door 4661 computed `0.001797…` and `2.656…e-05`).
  - It refuses exactly what it refused before. It is also a module new in this landing, not an incumbent.
  - Door 4661 noted "No capture exists of the bound-100 bytes go[ing red]". My sabotage (c) below is that capture.
- **`86a30ffa` (#125), the census that grows.**
  - **Tooth one.** For the two literals in `_CARD_FREE_HUMAN_ACTS`, tooth one `continue`s into `_card_free_legs`, which drives both legs through `ratify_artifact` and `revoke_artifact`.
    - It asserts the pending list is exactly the producer's one card-free row.
    - With the human: `{"sealed": 1, "quarantined": 0}` and the sealed `(literal, "human", handle)`.
    - Without: `{"sealed": 0, "quarantined": 1}`, the quarantine reason by name, and no second seal.
    - It is an arm that drives the literals, not a skip.
  - **`setUp`'s DELETE is narrowed** to leave those two literals. 0127's `eh_proof_immutable` refuses deleting them, and they are left folded, so they are inert to later folds.
  - **Does the new tooth still refuse an unregistered human act? Yes, measured.**
    - I planted `_PLANT_4725 = {"type": "human", …}` in `triage/handoff.py` and ran tooth two: `AssertionError: {'assign/store.py': 5, …} != {…}` (count 3 against the pinned 2); `Ran 1 test in 15.825s` / `FAILED (failures=1)`. Plant removed; 0 porcelain lines.
    - Maker 4668's σ(a), a listed literal removed from `HUMAN_ACT_LITERALS`, was red at the classification check (its record; I did not re-run it).
- **`419912b4` (#141):** an exact list gains one element. It is stricter, and door 4679's two sabotages showed "no walk-around".
- **`1eb8a901`, `f5c4a84d`, `fa196756`, `f1ad1d30`:** only the integers and their messages. AST: each changed method differs only there.
  - **`60cf49f2` (#116):** comments and docstring only in `test_migrations` ("No digit, assertion, regex or scanner changed").
- **`215793c8` (#126): message text only in the test.** The integer 84 is unchanged.
  - Its canon edits (§5.7 prose, §5.9 paragraph, one citation) move 0 parsed literals.
  - **Which follows which:** neither pin is bent to canon, and canon is not bent to a pin. At #118 canon's table followed the store, adding the three literals 0127 mints, and the unchanged `test_assignment_words` holds canon equal to the store both ways. At #126 canon's prose followed the schema's card-free arms, and no pin moved.
- **`db/apply_harness.py`, the 0121 line:** its `print` text only.
- **In-range edits to the two new modules** (never on `main`; read, not sabotaged unless named):
  - `40655db4` and `7acd5fd6`: SQLite handles closed; two invalid inputs added.
  - `bbca550c`: the check is made on the returned values.
  - `21413ccc`: the public eligibility expectation changed, and the `source_incompatible` check moved to the two lower readers.
  - `9887e5b5`: `claimed` → `reconcile`, following PR-117 (4) and #123, plus `recovery_pending` and two `paused` assertions.
  - `a2a0b71e`: P-W1's raw row is asserted first; docstrings.
  - `710a5c1b`: C-W3's docstring.
  - **The second amendment (AST, `8e9a12da` → `ca85a7df`).** Only E-W6 is removed; `_probe` and AM2-W1…W4 are added; the list of differing bodies is empty. **This confirms door 4712.**
  - **E-27 (`ca85a7df` → `d1af7320`).** 28 names are added (7 tests and 21 helpers); the list of differing bodies is empty. **This confirms door 4719: no incumbent check changed.**
  - **`e07a3e9b`.** Only E27-W3's body differs. With assertion messages neutralised it is AST-identical (`True`): a message and two docstrings.

## The instrument files
- **Scope.** `git diff --stat 76ba356a 5d5a58eb -- tools evals db/apply_harness.py .github` gives `db/apply_harness.py | 103 +++…-` and `tools/stranger_sources.json | 2 +-`, with "2 files changed, 102 insertions(+), 3 deletions(-)".
  - `evals/`, `.github/`, `scripts/`, `tools/session.py`, `tools/archmap.py` and `tools/stranger.py`: `git diff --quiet` exit 0.
- **`db/apply_harness.py`: `+101 −2`, all in #97 `7568bc4f`. There are four hunks:**
  1. `GLOBALS` gains `"spine.emergency_handoff_settings"`. This is an exemption from the catalog RLS check and the policy check, for the one-row fixed table above. It admits nothing the corpus does not carry.
  2. A new `probe_0127_governed_handoff()`, which is additive. Through the unchanged `psql`, whose `named` substring guard raises `EMPTY WITNESS` if the refusal is for another reason, it runs:
     - lawful positives: two real card-free artifact seals, rolled back; one `emergency_handoff` page; the three incumbent page subjects;
     - named negatives: `card_scope` (scope removed), `eh_artifact_event_shape` (wrong scope, and on a card), `pages_subject_kind_check` (`bogus_kind`), `eh_immutable` (settings UPDATE), `eh_settings_shape` (an extra key, a boolean).
  3. The 0121 `print` reworded: text only.
  4. The call `probe_0127_governed_handoff()`, placed after every incumbent probe and before `db-apply: GREEN`. It runs unconditionally under plain `python3` (`evals/run_evals.py:71`), so its `assert`s are live, and it cannot change what an earlier probe sees.

  **Does any hunk admit a weakening the corpus does not carry? No.** The two weakenings 0127 carries (the `card_scope` arm and the page word) are each re-witnessed by a named negative beside a lawful positive, and the exemption covers a table whose content is fixed by CHECK.
- **Where the declarations the brief attributes to the harness live.** `ALLOWED_WEAKENINGS["0127"]` and `KNOWN_WIDENINGS` are in `test_migrations.py`, same commit, and are judged in the table.
- **`tools/stranger_sources.json`:** one re-binding in the range (#148). There is no other.
- **The sealed set.** All 15 paths exist at both ends. `git diff --quiet 76ba356a 5d5a58eb -- <the fifteen>` exits 0. `tools/session.py`'s `SEALED` (12 paths) is a subset.

## The sabotages
Each was applied uncommitted in `S/4725/wt`, run, and then `git checkout --` with 0 porcelain lines. The diffs and logs are in `S/4725/`.
- **(a) An anchor move reverted alone on the tip.**
  - **`1eb8a901` reverted alone:** the reverted file equals the base's byte-for-byte (`git diff --quiet 76ba356a` rc 0), so its run is the cross-run above: `50 != 35` and `440 != 348`; red.
  - **`f1ad1d30` reverted alone** (numstat `1 4`): `AssertionError: 104 != 103 : the ENABLE ALWAYS TRIGGER anchor moved…`; `Ran 10 tests in 0.407s` / `FAILED (failures=1)`.
  - **The pin refuses the tip's count.**
- **(b) Pins widened beyond the tip** (two hunks, one run, each in its own test):
  - the ALWAYS anchor at 105 → `104 != 105`;
  - a third `DROP CONSTRAINT` in `ALLOWED_WEAKENINGS["0127"]` → `Lists differ: ['DROP CONSTRAINT', 'DROP CONSTRAINT'] != ['DROP CONSTRAINT', 'DROP CONSTRAINT', 'DROP CONSTRAINT']`;
  - `Ran 10 tests in 0.429s` / `FAILED (failures=2)`.
  - **Neither pin nor allowance can be widened silently.**
- **(c) A guard the range adds, removed.**
  - **The replay's original-response rule (#116).** In the replay branch only, `revoked_at` was set back to `to_jsonb`'s text (`1 1`).
    - Control: `Ran 1 test in 16.563s` / `OK`.
    - σ: `test_z_replay_revoked_at_is_first_response_text_on_a_trailing_zero_instant` **FAIL**, `AssertionError: {'art[140 chars]31503+00:00', … != {'art[140 chars]315030+00:00', …`; `Ran 2 tests in 19.621s` / `FAILED (failures=1)`.
    - Its sibling `test_z_replay_is_original_committed_response_even_after_revocation ... ok`, as the commit body predicts.
  - **(c′) An `eh_refuse` clause 0127 added in the range (#112 `d7fba52a`).** I removed the claim-before-authority pre-read (`0 2`).
    - Control: `Ran 1 test in 16.126s` / `OK`.
    - σ: `GovernedHandoffCutBStore.test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` **FAIL**, `psycopg.errors.CheckViolation: eh_entry_authority` / `AssertionError: 'eh_entry_authority' != 'eh_permit_claim'`; `FAILED (failures=1)`.

## The register's bar for L8
The rule is the register's header: "Every change to a checker, gate, guard, workflow or `tools/` instrument that lands by the hand is entered here before it merges: what changed, why, the doors (one ordinary review; one door charged only with the bypass question), the revert command, the digest". The precedents are entry 13 (a db-apply line and an anchor move), entry 14 (a re-binding), entries 4 and 5 (pinned sets move only by an edit a door reads) and entry 8 (deletions). Maker shas map to stack shas by `patch-id --stable`, and all are EQUAL: `750a522e`→`f1ad1d30`, `3789d035`→`d7fba52a`, `15f810a4`→`1eb8a901`, `745217ce`→`60cf49f2`, `577b9b5b`→`f5c4a84d`, `2373b9a6`→`86a30ffa`, `43d64638`→`215793c8`.

| Entry L8 owes | Ordinary door on record | Bypass door on record | Draft in P |
|---|---|---|---|
| #97 `7568bc4f`: harness `GLOBALS`, the 0127 probe, the 0121 text; `GLOBAL_TABLES`, `ALLOWED_WEAKENINGS["0127"]`, `KNOWN_WIDENINGS` | 4651, "bounded SOURCE-WITNESS SAFE" (later-witness), and CB-BF1 ordinary SAFE at `d60e87e8` | 4645 source bypass, "CONDITIONAL" at `7568bc4f`, then "Bounded SOURCE-CURE SAFE: CB-BF1 is closed at `d60e87e8`" (source only: "I did not execute these guards"). **This door: NO** on the final bytes | none |
| #110 / #111 / #116: ALWAYS 67→103→104, RLS 56→63, prose | #111: 4655 SAFE. #116: 4661 SAFE. **#110: the root's review only** (4708). The 103 was re-derived by 4655 at `fa196756` and by me | **this door: NO** | none |
| #114: governed FKs 35→50, RI triggers 348→440 | 4658 SAFE | **this door: NO** | none |
| #118 + #126: surfaces 76→84, the canon literal table, the message | 4665 SAFE; 4675 SAFE | **this door: NO** | none |
| #125: the human-act census | 4674 SAFE | **this door: NO** | none |
| #141: the living-loop element | 4678 SAFE (re-check at `276fde73`) | 4679 SAFE ("no walk-around") | `living-loop-element-register-entry-prepared.md` (with its dated line) |
| #148: the re-binding | 4678 (the changed file) | 4704 **NO** | `stranger-rebinding-register-entry-prepared.md` |
| #153–#154: E-W6 deleted, AM2-W1…W4 added | 4711 SAFE | 4712 **NO** | maker 4706 `REPORT.md` :179–218, to be corrected by 4711 finding 7 (items 1–5) and 4712 A1/A3 |
| #155–#157: E-27 | 4719 SAFE on `d1af7320`. `e07a3e9b` has none | none owed: additions and words, per 4719 and doctrine §6 | — |

- **Ruling 123 for #148, condition by condition:**
  1. **The changed file signed by an ordinary door: met.** 4678 SAFE on the element, whose blob is unchanged to the tip.
  2. **A second door answering NO in writing: met.** 4704.
  3. **One digest per changed file: met.** It is one, and the only bound file that moved.
  4. **The refusal recorded first: met.**
     - `P/oracle-276fde73-20260930/capture.txt` shows shard 1 `FAILED (errors=44)` on that cause and `== RESULT: RED ❌ ==`, completed 20:32:12Z.
     - `P/shards-whole-1be34465-20260930/` is a second red at `1be34465`, not at `276fde73`, completed 21:05:53Z.
     - Both precede 4704's report (04:35 IST on 2026-09-30, which is 23:05Z on 2026-09-29).
  5. **An entry, a revert path and a digest: drafted, not yet entered.** They are owed at L8's cut.
- **Not entries, by the register's notes:** the additive witness modules (`test_governed_handoff*`, the overlay-release class, `Ledger.test.tsx`); #120 (product conformed to an unchanged reader scan); #117 (a bound in a module new to `main`).

## The bypass question, answered
NO

- **The pins.** Every re-pinned count, anchor and allowance moves by exactly what 0127 (and #104/#139) add. I measured this by each test's own rule at both ends and crosswise, and every pin is exact. The moves are: ALWAYS +37 (0127's own 37 triggers); RLS +7; governed FKs +15; RI triggers +92; surfaces +8; the L6 list the two drops 0127 carries; the widening set one tuple; the canon table +3 literals.
- **The exemption.** The one exemption added (`emergency_handoff_settings`) covers a table whose content is fixed by CHECK to one immutable row of 14 integers.
- **Teeth.** No incumbent assertion, pattern, negative, scanner or parser is removed or loosened. The harness only gains a named probe; incumbent methods are AST-unchanged outside the named integers and messages.
- **The assertion changes.** The one changed bound (`d5ddb3f4`) refuses the defect with certainty at either bound and only lowers false reds. The census widening still refuses an unregistered human act (my plant).
- **The contract and the sealed set.** The contract re-binds exactly the doored bytes, the old digest is refused, and the sealed set is untouched.
- **The sabotages.** My sabotages (a), (b), (c) and (c′) are each refused by a named witness.

## BLOCKING
**None.**

## Advisory
- **A1. The brief carries four imprecisions, none affecting the answer.**
  - `db/apply_harness.py` changes by `+101 −2`, not `+102 −1`; 102/3 is the total with `stranger_sources.json`.
  - `ALLOWED_WEAKENINGS["0127"]` and `KNOWN_WIDENINGS` live in `test_migrations.py`, not the harness.
  - The harness's four hunks and those declarations are all #97 `7568bc4f`, a commit the brief's list omits.
  - `P/shards-whole-1be34465-20260930/` records head `1be34465`. The `276fde73` refusal is in `P/oracle-276fde73-20260930/capture.txt`.
- **A2. No register draft exists for five of L8's entries: #97, #110/#111/#116, #114, #118/#126 and #125.**
  - L8's records commit must write them, each naming its ordinary door (table above), this door as the bypass, and a revert path. Each anchor revert goes with 0127, never alone: my (a) shows a lone revert is red.
  - The #97 entry should record the byte proof that 0127's `card_scope` keeps 0120's arms byte-identical and adds one arm. The L6 list's two identical tokens cannot say which constraints drop (4645's own caveat).
- **A3. #110 (67→103, 56→63) has only the root's review.** Its values are right (re-derived by 4655 and by me). The L8 composition door (4708 A10) should name it.
- **A4. `e07a3e9b` has no door on record.** My AST proof shows the only non-docstring change is one assertion message. The L8 composition door should name it.
- **A5. db-apply has run live on 0127 only up to `8e9a12da`,** in the recorded oracle GREEN, `db-apply ✓ pass`, whose harness bytes equal the tip's.
  - 0127 moved after that (`+18 −2`, guard bodies at M:773–1348, not `card_scope`, pages or settings).
  - L8's full oracle at the cut must show db-apply green (4708 A10).
- **A6. Two `acceptance_…` methods in `test_governed_handoff` sit outside default discovery by design (PR-97, PR-110).**
  - The 30-minute stale seal is therefore not in the gate.
  - It is disclosed in the module and is not a bypass of any incumbent check. L8's body should say so.
- **A7. `test_human_act_actor`'s ceilings belong in its register entry.** They are the module's own `ponytail:` lines: `_CARD_FREE_HUMAN_ACTS` is hand-copied from 0127's SQL, and SQL producers are hand-listed in `HUMAN_ACTOR_SITES`, so a future SQL producer of a human act is invisible to the AST sweep. By reading, a third card-free literal would not pass silently: it would need a `_HUMAN_ACT_PAYLOADS` entry or raise `KeyError`.
- **A8. Sabotage (b) carried two hunks in one run.** Each was refused by its own test method; disclosed rather than hidden.

## Could not verify
- **db-apply at the tip.** I did not run `db/apply_harness.py`: its container name is the fixed `spine-scratch-pg`, shared with any oracle run on this machine, and it executes `session_replication_role` probes of its own. The probe's live behaviour at the tip's 0127 is established only by reading and by the `8e9a12da` record.
- **The whole `test_tenant_coherence` green at the tip.** Its RI test's live leg sets `session_replication_role`, so I ran it only in red configurations, where it stops before that leg. The green figures (50/440, soft 0) come from the test's own SQL through `census.py`, not a green run of the method.
- **Beyond this machine:** the full oracle, CI, Linux and Python 3.12 (I ran 3.14.3), vitest, `test_stranger` (I ran `check_source` only), and whether GitHub's `main` has moved past the local `origin/main` `76453f0d`.
- **Other doors' runs.** I re-ran none of their sabotages. The #125 maker σ(a) and 4679's two sabotages are their records.
- **Door 4665's second sha `a18365b0`** is not in this object store.
- **The founder's digest lines and ruling 123's "your digest".**

## Closure
- **Slips, disclosed; none changed anything.**
  - zsh read `echo ======` as a command and printed `===== not found`.
  - One loop failed on zsh's no-word-split; I re-ran it as separate calls.
  - `docker rm -f -v spine-intake-test-pg-4725` printed no name. The filter query after it printed nothing, so the container is gone.
- **No command was refused by the harness.**
- **Container.** `spine-intake-test-pg-4725` is absent.
- **Volumes.** 9 before and 6 after, 0 new. The three gone were in use when I started by `spine-intake-test-pg-1`, `-4` and `-6` (the oracle run), which were up at my start and absent by my end. I never touched them. None of mine remains.
- **Processes.** `pgrep -fl 'scratchpad/4725'` exits 1.
- **Scratch worktree.** `S/4725/wt` was clean at `5d5a58eb`; `worktree remove` rc 0; `worktree list` has 0 entries for 4725.
- **Untouched trees.** W2's HEAD is `ref: refs/heads/codex/governed-handoff-root-r3`, and that branch is at `5d5a58eb…` (read from the gitdir, not run in W2). The orchestrator's worktree has 0 porcelain lines.
- **Files.** Only under `S/4725/`: scripts, logs, sabotage diffs, census JSON and the volume and container lists. No walled path and no vault path was opened.

SAFE
