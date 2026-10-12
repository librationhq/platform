*Saved verbatim by the orchestrating hand from worker 5024's round-3 SubagentHandback message (M-AC9 round 3, the mechanical round toward the landing cut; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:50 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5024, ROUND 3: AC-9 toward the landing cut. Report.

Items 1–3 are each committed; items 4–6 are in this report and not applied. All five named modules are green at the new tip. Nothing was pushed or fetched, no assertion changed, and no code line changed (the one product-file change is a docstring sentence).

**Branch and clock.** Branch `claude/ac9-bitemporal-5024`, built on `ac0ad9b36`. The clock (`date`) read 05:40:21 IST at the start and 05:48:12 IST at the end. Your message said "past 05:45"; my clock read 05:40 when I began.

## State measured at the start
- HEAD was `ac0ad9b360e3463061ed840da6facce329066112`, and porcelain was 0 lines.
- There are 70 ignored `.pyc` files (door 5059's 65 and my 5 from round 1). I left them in place, and there are still 70 at the end.
- Containers named 5024: 0 at the start and 0 at the end (`docker ps -a` exit 0).

## Commits
Each ends with `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
1. `e121846ba`, item 1: entry 32's revert path, written once.
2. `cff8e8374`, item 2: entry 32 names its doors by report path and verdict.
3. `be085769a`, item 3: `as_of`'s ceiling, as one docstring sentence.

`git diff --numstat ac0ad9b36..HEAD`:

| file | numstat | lines | sha256/16 |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | +11 −0 | 754 | 477c10512847fd01 |
| packages/spine/store/as_of.py | +6 −1 | 158 | ed3ec908f61d2cf2 |

## Item 1: the revert path, newest first
The new bullet under entry 32 gives the path back to main's binding by sha:
1. Reverse `ac0ad9b36`'s hunks in `packages/spine/tests/test_journey_5_verifier_establishes.py` and `tools/stranger_sources.json`.
2. Then reverse `e386bd203`'s hunks in the same two files.

It says that at landing the hand replaces these shas with the landed sha.

**Measured** on copies of the two files in my scratch directory:
- `git apply -R` of `ac0ad9b36`'s patch: exit 0. Then `git apply -R` of `e386bd203`'s patch: exit 0.
- Each result `cmp`s equal to `a2eed0dfb`'s file: journey 5 exit 0, the contract exit 0.

## Item 2: the doors, by report path and verdict
All three are under `exchange/session-2026-10-11-claude/floors/`. That directory is untracked in H; `ls-files --error-unmatch` refuses it.
- `DOOR-AC9-a-5059.md`, the ordinary door over `a2eed0dfb..e386bd203`. Last line `SAFE`.
- `DOOR-AC9-a-r2-5059.md`, the ordinary door over the bound bytes `e386bd203..ac0ad9b36`. Last line `SAFE`.
- `DOOR-AC9-b-5069.md`, the ruling-64(b) and ruling-123 bypass door. Last two lines `NO`, then `SAFE`.

The bullet says ruling 123's gate is met for the bound bytes, that the earlier OWED marks stay as history, that the entry takes its number at landing, and that the founder's digest comes after the landing.

## Item 3: `as_of`'s ceiling
One sentence was added to the module docstring:
- `as_of` trusts the rows it is handed;
- tenant safety lives in `card_events`: the session guard, the `tenant_id` predicate, and the table's forced row-level security;
- the shipped bypassing role does not meet that row-level security, so the predicate is the one guard against another campus's card id;
- a future caller that builds rows another way inherits none of it.

No code line changed, and `archmap --check` is still byte-equal.

## Item 4: ledger row moves (drafted, NOT applied; ruling 125)

**Current rows**, from `git show a2eed0dfb:exchange/CAPABILITY_LEDGER.md` (byte-equal to the branch's copy):
- `:145` `| AC-9 | ac | "What did the system know about card X at time T": no as-of query layer exists, and no witness | — |  | UNMEASURED |  | RED |`
- `:178` `| G-A9-a | ac | An as-of query layer over `spine.events` (system time) and over the graph and memberships (valid time) | — |  | UNMEASURED |  | RED |`
- `:179` `| G-A9-b | ac | The generative harness: 1,000 histories, 5 queries each, an independent reference model, 8 × 4 strata and 24 fixed probes | — |  | UNMEASURED |  | RED |`
- `:180` `| G-A9-c | ac | The 23P01 exclusion-constraint leg | — |  | UNMEASURED |  | RED |`

**Drafted rows**, all four RED → AMBER under the ledger's AMBER rule (mechanism and witness named; floor `UNMEASURED`; only part built). Evidence is left empty, because the door reports are not tracked files yet.
- `| AC-9 | ac | "What did the system know about card X at time T": only part is built. The system-time half answers over the sealed events for one domain, routing, each answer carrying its event ids and its release when the fact carries one, held to an independent reference model; the 23P01 leg stands on the memberships mirror. The valid-time half (G-A9-a), the sealed lane's strata (G-A9-b) and a product catch of 23P01 (G-A9-c) are not built | packages.spine.store.as_of::as_of; packages.spine.store.as_of::card_events; migration:0129_one_live_window_per_membership.sql | tests/test_ac9_bitemporal.py::Bitemporal::test_1000_HISTORIES_5024_EXACT_MATCHES_against_the_reference; tests/test_ac9_bitemporal.py::Bitemporal::test_the_24_BOUNDARY_PROBES_answer_as_the_hand_written_table; tests/test_ac9_bitemporal.py::Bitemporal::test_two_LIVE_OVERLAPPING_beliefs_are_REFUSED_23P01_by_name | UNMEASURED |  | AMBER |`
- `| G-A9-a | ac | An as-of query layer over `spine.events` (system time) and over the graph and memberships (valid time). Only part is built: the system-time half over `spine.events`, for one domain (routing). The valid-time half over the graph and memberships is not, and an event's effective instant comes from a payload key no producer seals yet | packages.spine.store.as_of::as_of; packages.spine.store.as_of::card_events | tests/test_ac9_bitemporal.py::Bitemporal::test_the_24_BOUNDARY_PROBES_answer_as_the_hand_written_table; tests/test_ac9_bitemporal.py::Bitemporal::test_a_LATER_SEQ_with_an_EARLIER_STAMP_is_known_by_its_stamp; tests/test_ac9_bitemporal.py::Bitemporal::test_a_card_NOTHING_SEALED_is_refused_never_answered_empty | UNMEASURED |  | AMBER |`
- `| G-A9-b | ac | The generative harness: 1,000 histories, 5 queries each, an independent reference model, 8 × 4 strata and 24 fixed probes. Only part is built: the harness, the reference model and the hand's 24 probes, over the six event kinds. The sealed lane's 8 × 4 strata and its fixed 24 are SEALED — PENDING, so the harness's match count is the floor's number without the floor's mandatory strata and this row stays short of GREEN | packages.spine.store.as_of::as_of | tests/test_ac9_bitemporal.py::Bitemporal::test_1000_HISTORIES_5024_EXACT_MATCHES_against_the_reference | UNMEASURED |  | AMBER |`
- `| G-A9-c | ac | The 23P01 exclusion-constraint leg. Only part is built: the constraint refuses two live overlapping beliefs on the memberships mirror as 23P01, naming itself (ruling 133). No product writer of the mirror exists, so no product code catches 23P01 yet, and the adjacent-parent-windows PERIOD-FK case is not built | migration:0129_one_live_window_per_membership.sql | tests/test_ac9_bitemporal.py::Bitemporal::test_two_LIVE_OVERLAPPING_beliefs_are_REFUSED_23P01_by_name; tests/test_ac9_bitemporal.py::Bitemporal::test_a_belief_SUPERSEDED_first_is_NOT_refused; tests/test_ac9_bitemporal.py::Bitemporal::test_two_ADJACENT_windows_are_NOT_refused | UNMEASURED |  | AMBER |`

**The counts block moves with the rows:** `state AMBER: 60` → `64`, and `state RED: 63` → `59`.

**Checked, not applied.** I applied the four rows and the two counts to the worktree's ledger temporarily, ran `test_capability_ledger` once (worker 5024), and restored the bytes.
- Result: `Ran 3 tests in 0.800s` / `OK`, exit 0.
- The restored file's sha256 equals the original's, and porcelain is 0.
- The script and the rows file are in my scratch directory (`5024/ledger_draft.py`, `5024/ledger-draft-rows.md`).

## Item 5: every place the number 0129 appears on the branch
I diffed per-file counts of `git grep '0129'` between `a2eed0dfb` and HEAD. Main's 42 hits are unrelated and unchanged; for example, a hex substring in `test_third_party_verifier.py`'s digest in `stranger_sources.json`.

What the branch adds:
- **The file name:** `db/migrations/0129_one_live_window_per_membership.sql`.
- **Inside that file:** `:1`, the title line; `:44`, the collision-class sentence; `:73`, `VALUES ('0129', …)` in the `schema_migrations` insert.
- **`ARCHITECTURE_MAP.md:1300`:** the migration table row. Regenerate with `tools/archmap.py`.
- **`packages/spine/tests/test_ac9_bitemporal.py`:** `:81` "Before 0129: F9 FAILS", `:90` "Under each sabotage of 0129", and `:386`, the 23P01 witness's docstring "0129 refuses the …". All three are prose; no assertion names the number.
- **If item 4's draft is applied:** the `migration:0129_…` mechanism in the AC-9 and G-A9-c rows.
- **Absent:** `test_migrations` names no file (its anchors count, ALWAYS 106 / RLS 64); journey 5's prose, `as_of.py`, entry 32 and `stranger_sources.json`'s bound lines carry no 0129.
- **So renumbering touches no bound file and needs no further journey-5 re-binding.** It is one mechanical act: rename the file, change those six text sites (three in the migration, three in the test docstrings), regenerate the map, and re-check the ledger mechanism if the rows have landed.

## Item 6: the round-3 note
I read "the round-3 note under entry 32" as this report, the same way round 2's item 4 called its note "your report, as a message". Items 1 and 2 already put the revert order and the doors into entry 32 as bullets. I did not also commit the ledger draft and the number list into the register: a ledger draft is the hand's to apply, not a checker change.

If you want them in entry 32 too, that is one more append-only commit. Say so.

**What the note carries:**
- **The doors,** quoted by path: `floors/DOOR-AC9-a-5059.md` `SAFE`; `floors/DOOR-AC9-a-r2-5059.md` `SAFE`; `floors/DOOR-AC9-b-5069.md` `NO` / `SAFE`. SHA256 prefixes: `fe8452757a07de15`, `e90101fd1b862ef9`, `4c617508c1f5bbdc`.
- **The ledger draft:** item 4.
- **The number list:** item 5.
- **The revert order, newest first:**
  - for the binding: `ac0ad9b36` then `e386bd203`, as two-file hunks;
  - for the whole branch: `be085769a cff8e8374 e121846ba ac0ad9b36 ce4a181fa 1c2c3cecb e386bd203 9aaaaf2d4 6eb0ed4d8 acd38e947`.

## Modules (worker 5024, one module per call, at tip `be085769a`)

| module | result | wall time |
|---|---|---|
| test_ac9_bitemporal | `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4256, 'retracted': 22, 'none': 746}); sealed in 53.4s, 59.6s in all` / `Ran 7 tests in 97.181s` / `OK` | real 97.49 |
| test_journey_5_verifier_establishes | `Ran 1 test in 41.725s` / `OK` | real 42.59 |
| test_migrations | `Ran 10 tests in 0.461s` / `OK` | real 0.56 |
| test_suite_integrity | `Ran 6 tests in 44.856s` / `OK` | real 45.10 |
| test_capability_ledger | `Ran 3 tests in 0.740s` / `OK` | real 2.52 |

## The rest
- **Map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data guard** (`non_fictional_pii`): `[]` whole-text and 0 hits line by line, over this round's 17 added lines, the branch's 797 added lines since `a2eed0dfb`, and the 4 drafted ledger rows.
- **Tree:** porcelain 0. No `cd` in a chain, no variable named `path`.

## Not done, and why
- **Ledger rows:** not applied. They are the hand's to move at landing (ruling 125).
- **The 0129 number:** stays provisional; it is fixed at integration.
- **Door 5059 round 2's A1 and A2 stand as written.** The records commit `e884b36e9` and `STATE-2026-10-11.md` are on no published ref yet. Publishing them is the hand's records landing, not mine.

**Revert of this round:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac9-bitemporal-5024 revert --no-edit be085769a cff8e8374 e121846ba`

be085769a2e56081eb9a62909e36b3cdf9993e28
