*Saved verbatim by the orchestrating hand from door 5101's round-3 SubagentHandback message (DOOR-STAGING1-a round 3 over STAGING-1's round 4, `63f3b176b..bbdc90fe2`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:47 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5101, round 3: ordinary door over STAGING-1's round 4, `63f3b176b..bbdc90fe2` on `claude/staging1-5100` (four commits)

I am Claude Opus 5.5, worker id 5101, and I built none of this. Report-only: I edited, committed, pushed and fetched nothing, ran no `gh`, and spawned no agent. Door 5102 reads the witness line in parallel; that line is its item, but I measured it as mandate item 3 asks.

**Clock** (local machine clock, IST, read with `date`):
- Opened `Tue Oct 13 12:38:43 IST 2026` (`07:08:43 UTC`).
- Closed `12:46:17 IST`.

**State** (read with `--no-optional-locks`):
- W at open and at close: HEAD `bbdc90fe2186ecf6d37d313c7f45f1a8954429cc`, porcelain `0`.
- History is linear: 0 merges, and `63f3b176b` is an ancestor of the tip.
- Numstat matches the hand's figures: 0129 +14 −8, CHECKER_CHANGES +21 −0, test_staging_kept +13 −3.

**The export and the walls:**
- `git archive bbdc90fe2 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` returned pipestatus `0 0`.
- The three walled directories are absent ("No such file or directory" ×3).
- A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` returns `0`.
- The indexed copy holds 1757 files, equal to the tip's file count with the walled prefixes filtered out by name.

### Evidence, by mandate item

**1. My A1: the enumeration of readers that use `folded`.** The header lines 37-43 and the docstring lines 5-11 now name:
- three readers that filter: `worker.py:924-926`, `notify/correction.py:383-385` and `triage/ratify.py:280-282`;
- one module that reads `folded` and branches on it: `triage/handoff.py` (`:374`, `:681`, branch `:393`).

All five cited lines carry what is claimed at the tip, read with `sed -n` on each line.

**Re-grep, three ways, outside tests:**
- **(a)** The quoted-fragment grep over `packages web/src tools scripts infra verifier` finds `folded` in SQL only at:
  - worker.py:926
  - correction.py:385
  - ratify.py:282
  - handoff.py:374 and :681
  - fold.py:349, :480 and :506 (the fold's own select and two flips)
- **(b)** `r2/tools/folded_readers.py` (it joins string seams) gives the same set. Its other hits are prose.
- **(c)** Every non-comment line naming `folded` is either prose or Python branching on the fetched value:
  - handoff.py :380, :393, :394;
  - handoff.py :627, :655, :657.

**Verdict on item 1:** the enumeration is complete within the population the sentence names, F2's seventeen production lines plus six views. Three of the seventeen filter in a WHERE and two branch on the column, so "most not filtering" holds at 14 of 17. Two precision notes are in A1 below.

**2. My A2: FOLD-ROLE-1.** I read H's tracked `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`, which is committed on the hand's branch at `36d6b11c8`.
- Line 1332, the 12:28 section: "the hand opens docket item **FOLD-ROLE-1** (ruling 262's hardening: the fold under its own role; the chain closed to `spine_app`; DISABLE TRIGGER refused to non-superusers; plus the `synthetic` flip guard from REG-1's doors) — recorded here as the docket entry."
- Line 1334 (REG-1): "both measured that the app role can flip its own campus's `synthetic` flag … the flip guard … is a precondition for AC-16's consumer and for any real campus — docketed under FOLD-ROLE-1."

The header's citation names the same four contents, and attributes the flag measurement to REG-1's doors. **It is honest as written.** Two nuances are in A2 below.

**3. The witness line (`7fc76897c`).**
- **Is a case-only change a true change?** Measured with `r3/tools/cased.py` at the tip (`datcollate/datctype: ('en_US.utf8', 'en_US.utf8')`):

  | comparison | result |
  |---|---|
  | `jsonb '=' : False` | a true change under jsonb's own `=` |
  | `jsonb::text '=' (0129's comparison): False` | a true change under 0129's comparison |
  | `lower(jsonb::text) '=' (D11): True` | D11 cannot see it |

  The maker's "yes" holds.
- **Driven:** `[spine_app] fresh folded=False cased flip: REFUSED 23514 constraint=staging_rows_are_kept`, and the same for `[owner]`.
- **Does it bite D11? Reproduced once.**
  - I ran the tip's witness against a copy of the tip with 0129's comparison replaced by `lower((to_jsonb(OLD) - 'folded')::text) = lower((to_jsonb(NEW) - 'folded')::text)` (that `diff` is the only change).
  - Result: `Ran 6 tests in 20.718s` / `FAILED (failures=2)`. Both failures are `test_the_FOLDS_FLIP_is_the_ONE_write_and_it_carries_nothing`, for `(role='spine_app')` and `(role='owner')`, each with `AssertionError: Error not raised : ADMITTED: UPDATE spine.event_staging SET folded = true, payload = jsonb_set(payload, '{notice_id}', '"N-KEPT"') WHERE …`.
  - So it bites D11, on the new line alone.
- **Counts:** `self._refused(` call sites 14 → 15. AST assertions 15 → 15 and tests 6 → 6, no per-kind change. The 3 removed lines are docstring lines.

**4. The product SQL is unchanged.** I ran `r2/tools/sqlcmp.py` twice.
- `63f3b176b` → tip:
  - `tail-from-BEGIN equal: True bytes 1229 1229`;
  - whitespace-normalised `strip_comments` equal: `True`;
  - `changed lines 22 (+14 -8) non-comment changed lines: 0`.
- `b394962ed` → tip, the tree my round-1 live drive measured: `tail-from-BEGIN equal: True bytes 1229 1229`.
- The harness: `git diff --quiet 63f3b176b bbdc90fe2 -- db/apply_harness.py` gives exit `0`. My round-2 harness GREEN covers the same SQL and the same harness.

**5. The round-4 note.** `exchange/CHECKER_CHANGES.md` is +21 −0, with `0` removed lines, so append-only.
- **Both round-2 verdicts are quoted correctly against the saved files:**
  - `DOOR-STAGING1-b-r2-5102.md` contains "**Verdict: SAFE.** B1 is cured. Nothing is blocking." (`grep -c -F` = 1), BLOCKING "**None.**" at :88-90, and last line `SAFE`.
  - `DOOR-STAGING1-a-r2-5101.md` has BLOCKING "**None.**" at :141-143 and last line `SAFE`.
- **The literal revert line** (the appending commit, then 21 shas) equals `git rev-list a2eed0dfb..bbdc90fe2` exactly, 22 commits, newest first.
- **Its statement that main moved is true.**
  - `659efeedd 2026-10-13 12:20:50 +0530 land: the RI hardener names its catalogs … HARDENER-1 … (#327`.
  - `e397136c5 2026-10-13 02:22:32 +0530 records, third landing, sixth cut …`.
  - `a2eed0dfb` is an ancestor of `659efeedd`.
- Its line "the door's round-1 figure came from a grep cut at `| head -20`, and the door says so" is accurate.

**6. Modules, once each, one per shell call, `SPINE_TEST_WORKER=5101`**

| check | result |
|---|---|
| `test_staging_kept` | `Ran 6 tests in 18.267s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 19.824s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.469s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 43.346s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 13.512s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |

In total: 5 modules, 41 tests, all OK.

- **The person-data guard** (`pii.py`'s `non_fictional_pii`, one `git diff --no-renames --text -U0` per path) over round 4 gives `paths=3 added_lines=48 hits=0`, equal to the 48 claimed. Controls: a look-alike domain gives `['email']`; a fictional pair gives `[]`.
- **Not re-run:** the six cleanup modules, the journeys, `test_governed_handoff`, `test_living_loop`, `test_migration_release`, `test_rls_probe` and `test_tenancy_guard`. Round 4 touches none of their files, and 0129's SQL is byte-identical. My earlier runs stand for them: round 1, 22 modules and 408 tests; round 2, 10 modules and 136 tests.

## BLOCKING

**None.**

## Advisory

- **A1. Two small precision points in the reader sentence, both optional.**
  - "(:374, :681; :393)" gives one branch site for two reads. `:393` is where the `:374` read branches. The `:681` read's rows go to `_source_stage` (`handoff.py:625`) and branch at `:655` and `:657`. A precise citation would be "(:374, branching at :393-394; :681, branching at :655-657 in `_source_stage`)".
  - Outside the sentence's stated population, 0127's SQL functions also branch on `s.folded` (`0127:308-309`, `:349-350`). The sentence's scope ("seventeen production read lines and six migrations' views") excludes them, so it is not false. It would simply be complete with a clause.
  - Both are record, not behaviour. The header becomes immutable at landing, so if either is taken, take it then.
- **A2. FOLD-ROLE-1: the citation is honest, but it resolves only from the hand's branch, and it merges the hand's addition into the ruling's list.**
  - The entry lives in `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332`. That file is committed on the hand's branch (`36d6b11c8`), not on main. The header names no file, so a reader of a landed 0129 finds FOLD-ROLE-1 only if that file reaches main, or the item moves to a tracked docket.
  - The header reads "ruling 262's hardening before any real campus — the fold …, the chain …, DISABLE TRIGGER …, and the `spine.tenants.synthetic` flip guard". The state note says "**plus** the `synthetic` flip guard from REG-1's doors". The flip guard is the hand's addition, not one of ruling 262's three closures. One word ("plus", or "and, added by the hand,") would keep the founder's three closures distinct from it.
  - "Before any real campus" paraphrases the ruling's "before the first real campus", which is equivalent.
- **A3. The re-key is now owed, not hypothetical.**
  - HARDENER-1 is on main at `659efeedd` with its own `0129`.
  - This branch's `0129_a_staged_event_is_kept.sql`, its `"0129"` allowance key, the harness probe's `0129` name and marker, and the ALWAYS anchor (108 on this base) must therefore move to the next free number on current main, and the anchor must be re-measured there.
  - The round-4 note says so, and I confirmed main's move from the commit objects. I did not build or run the re-keyed tree.

## Could not verify

- **The re-keyed tree on current main** (`659efeedd` and later): not built, not run. Nor is the combined tree with AC-10.
- **The harness at this tip.** Not re-run. It is unchanged (`git diff --quiet` exit 0) and 0129's executable SQL is byte-identical to the round-3 tip, where I measured it GREEN.
- **Whether FOLD-ROLE-1 reaches main** or a tracked docket is the hand's act, and later than this door.
- **The interpreter and the database version.** Everything ran on local Python 3.14.3, psycopg 3.3.4 and the floating `pgvector/pgvector:pg18` image. CI's Python 3.12 is a different oracle.

**Disclosures.**
- **No walled path was opened.** In H, I read only the maker's round-4 report, the two round-2 door reports (grep and tail), `STATE-2026-10-11.md` (two lines, as the brief allowed), and read-only `git rev-parse`, `ls-tree`, `grep` and `log`. H has moved to `36d6b11c8` on the hand's branch. That is not my doing; I wrote nothing in H.
- **One shell call ran two read-only checks** (archmap and the person-data guard) and saved neither to a file.
- **Containers.** Only `spine-intake-test-pg-5101`, through `db_util`, removed by each module's `stop_db` and by each probe's `finally`. At close, `docker ps -a … | grep -c 5101` gave `0`.
- **Scratch at close.** The export, the indexed copy and the D11 copy are deleted. Kept under `scratchpad/5101/r3/`:
  - `tools/cased.py`;
  - `out/`: `folded_readers.txt`, `cased-tip.txt`, `d11-staging_kept.txt` and `m-*.txt`.

SAFE
