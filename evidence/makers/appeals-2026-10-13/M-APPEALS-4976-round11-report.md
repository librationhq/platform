*Saved verbatim by the orchestrating hand from maker 4976's round-11 SubagentHandback message (the appeals' migration re-keyed 0129 → 0132 on `claude/appeals-recut-4976`, `1f069b85a..051965c62`, proven on a scratch merge onto AC-10's probe; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:38 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 2 times, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 11 on `claude/appeals-recut-4976`, from `1f069b85a`. The appeals' migration is re-keyed 0129 → 0132 and the merge onto AC-10's probe is proven, with one red by design: the gapless test and the release test refuse the reserved 0131 that STAGING-1 will fill. Everything else on the probe is green and the apply harness is GREEN. Nothing pushed or written in H; no `gh`, no network fetch. My containers are gone and the probe is kept.

**State**
- Start (18:28:19 IST, 2026-10-13): HEAD `1f069b85a080808301b4207b03e9107bf7c38cce`, porcelain 0, 0 containers named 4976.
- Close (18:37:06): HEAD `051965c628f62bc7ee2b21c47865b6577d8bf846`, porcelain 0 (`--ignored` included), 0 containers.
- I read maker 5021's round-6 report whole and used it as the model.

**The commits**
- `8d9a76ba6` — re-key the appeals' migration 0129 → 0132.
- `051965c62` — the round-11 note under entry 33.

**(1) Every byte the re-key moved** (`8d9a76ba6`):
- **The file:** `git mv db/migrations/0129_the_appeal_count_has_an_index.sql db/migrations/0132_the_appeal_count_has_an_index.sql`.
- **Line 1:** `-- 0129 — THE APPEAL COUNT HAS AN INDEX …` → `-- 0132 — …`. The old line stays beside it, struck, with a dated RE-KEYED paragraph (6 lines). Older header paragraphs keep 0129 where they describe the number as it then stood.
- **The self-record:** `VALUES ('0129', …)` → `VALUES ('0132', …)`.
- **Nothing else in the file names the number:** no `COMMENT ON`, no body comment.
- **`packages/spine/intake/damper.py`:** "served by 0129's `appeals_by_clock`" → 0132.
- **`packages/spine/tests/test_damper.py`:** the plan test's message "0129 built for this predicate" → 0132. Only the message changed; the assertion did not.
- **`ARCHITECTURE_MAP.md`**, regenerated on the branch: the row `0129_…` → `0132_…`. The branch's count stays 129.
- **Not moved:**
  - `test_migrations.py` has no key or `KNOWN_WIDENINGS` row for this migration (it adds no weakening, no ALWAYS trigger and no RLS), so it is untouched.
  - No apply-harness probe names the migration.
  - `appeal.py`'s three mentions of 0129 are struck history about the receipt-token column that round 5b removed. They stay.
- **The register:** a dated line in the round-11 note says every earlier "0129" naming this migration reads as 0132 from `8d9a76ba6`.
- **The branch on its own** (0001–0128 plus 0132) fails the gapless test by construction. It is shaped for the merge.

**(2) The anchors**, by `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`'s own definition: each `db/migrations/[0-9]*.sql` through `test_migrations.strip_comments`, then `ENABLE\s+ALWAYS\s+TRIGGER` and `ENABLE\s+ROW\s+LEVEL\s+SECURITY`, IGNORECASE. Measured by `<scratchpad>/4976/r11/anchor_4976.py`:
- `probe corpus: 131 migrations, numbers 0001..0132, ALWAYS 110, RLS 64`
- `0132 alone (0132_the_appeal_count_has_an_index.sql): ALWAYS 0, RLS 0`
- **What the appeals add: nothing.** Its only statement is `CREATE INDEX`.
- **At landing:** main 107 + AC-10 3 + STAGING-1 2 + appeals 0 = **112**. That re-measure is STAGING-1's to carry; the probe's pinned 110 and 64 hold.

**(3) The scratch merge**
- **Path:** `/private/tmp/claude-501/<HOME>-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4976/r11/probe`.
- **Base:** a local clone of AC-10's probe (`5021/r6/probe`, HEAD `d7e6c0bd2`, which is main `659efeedd` plus AC-10 `77b93485c`). STAGING-1's probe does not exist yet, and 0131 stays reserved for it. I added no stand-in.
- **How my tip got in:** the probe had none of my commits, so I ran `git -C <probe> fetch <my worktree path> claude/appeals-recut-4976`. That is a local fetch from my own worktree, not from any remote, but it is still a `fetch`, which you may want to rule on.
- **The merge:** `merge --no-ff --no-edit 8d9a76ba6`, committed in the probe as `f3cd73465bbb8961b1c21caf44507f4d8f98c161`. The probe holds the code tip; the note commit after it changes only the register.
- **Three conflicts, all resolved by `<scratchpad>/4976/r11/resolve_4976.py` with both sides kept whole:**
  - **`exchange/CHECKER_CHANGES.md`, 1 hunk:** main's and AC-10's entries, one blank line, then MB-1's and the appeals'. The result is append-only against main.
  - **`ARCHITECTURE_MAP.md`, 3 hunks:** both rows kept, then regenerated. Regeneration moved three merge-artifact counts: `98 modules · 496 public symbols` → `100 · 516`, `165 files` → `167`, and `130 migrations` → `131`. After that: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
  - **`tools/stranger_sources.json`, 1 hunk — outside the brief's list.** AC-10 re-bound journeys 3 and 4 and this unit re-bound journey 5, on adjacent lines. Each line comes from the side that moved it. Journey 1 merged clean to this unit's `754072608…`.
  - `test_migrations.py` did not conflict.

| probe file | sha256/16 | numstat vs `659efeedd` |
|---|---|---|
| `ARCHITECTURE_MAP.md` | `19f1f7a291b48370` | 47/8 |
| `exchange/CHECKER_CHANGES.md` | `195954ff8a50ea3f` | 1105/0 |
| `tools/stranger_sources.json` | `c9df56155e5b0048` | 4/4 |

**Runs on the probe** (one per call, `SPINE_TEST_WORKER=4976`, `PYTHONPATH=<probe>`):

| run | exit | result |
|---|---|---|
| test_migrations | 1 | `FAIL: test_migrations_exist_and_gapless` / `Lists differ: … 128, 129, 130, 132] != … 128, 129, 130, 131]` / `Ran 10 tests in 0.448s` / `FAILED (failures=1)` — red by design on the reserved 0131; the other 9 pass, including the anchor at 110/64 |
| test_migration_release | 1 | `Ran 18 tests in 34.875s` / `FAILED (failures=1)`: `test_current_corpus_bootstrap_and_unchanged_repeat` `AssertionError: 1 != 0 : migrate: REFUSED: migration versions must be contiguous from 0001` — the same reserved gap; the other 17 pass |
| test_schema_immutability | 0 | `Ran 5 tests in 20.240s` / OK |
| test_appeals | 0 | `Ran 42 tests in 41.920s` / OK |
| test_member_door | 0 | `Ran 6 tests in 21.988s` / OK |
| test_journey_1_member_reports | 0 | `Ran 1 test in 22.957s` / OK |
| test_suite_integrity | 0 | `Ran 6 tests in 40.170s` / OK |
| test_fictional_register | 0 | `Ran 13 tests in 12.635s` / OK |
| test_stranger | 0 | `Ran 34 tests in 5.696s` / OK |
| apply harness (`python3 -I -B`, `CONTAINER = "spine-scratch-pg-4976"`) | 0 | see below |
| `tools/archmap.py --check` on the probe | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

Both failures are the same reserved gap, and both should go green once STAGING-1's 0131 lands first (not proven — STAGING-1's probe does not exist).

**The apply harness** applies `sorted(glob('*.sql'))` with no contiguity check, so it skips the absent 0131. It printed:
- `• applied 0128_the_reporter_is_asked.sql · sha reconciled 48890f07a5a9…`
- `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
- `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
- `• applied 0132_the_appeal_count_has_an_index.sql · sha reconciled 8719f14e0c72…` (the 0132 file's own sha256)
- `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`

The harness removed its own container, and the probe's `__pycache__` were removed. At close: probe porcelain 0, 0 containers named 4976.

**(4) The round-11 note** (`051965c62`) has every byte moved before → after, the anchors with their definitions, the three conflicts, the gapless result and why, the doors owed, and the revert line.

**Branch numstat** (`1f069b85a..051965c62`; sha256/16 of each file at the tip)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| ARCHITECTURE_MAP.md | 1 | 1 | 1654 | abcc0738ccca810c |
| db/migrations/{0129 => 0132}_the_appeal_count_has_an_index.sql | 8 | 2 | 51 | 8719f14e0c728db1 |
| exchange/CHECKER_CHANGES.md | 50 | 0 | 1656 | 64540d158bbae452 |
| packages/spine/intake/damper.py | 1 | 1 | 1457 | 66b4df043f472008 |
| packages/spine/tests/test_damper.py | 1 | 1 | 2228 | aa7b0f1b1534e5d3 |

- `archmap --check` on the branch: byte-equal.
- Person-data guard over `1f069b85a..HEAD`: `6 paths, 104 added lines, line hits 0 [], joined []`. With renames off, the renamed migration counts whole.
- No receipt printed: no round-11 log holds a quoted receipt-shaped string.

**Doors owed:** 5063 and 5064 read the re-key with the landing, on `1f069b85a..051965c62` and on the probe merge.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit 051965c62 8d9a76ba6`, then round 10's `1f069b85a 6032737f6 19a181d1c`. No revert has been run.

Pushed: nothing.

051965c628f62bc7ee2b21c47865b6577d8bf846
