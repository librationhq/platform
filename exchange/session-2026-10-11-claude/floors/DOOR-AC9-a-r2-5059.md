*Saved verbatim by the orchestrating hand from worker 5059's round-2 SubagentHandback message (DOOR-AC9-a round 2, the ordinary door over maker 5024's round-2 delta e386bd203..ac0ad9b36; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:33 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5059, ROUND 2 — AC-9's corrected lines (maker 5024, `e386bd203..ac0ad9b36`). Report-only.

All three corrections are true, the second re-binding is sound, and the four modules are green, so the verdict is SAFE. I read the maker's round-2 report whole and re-read only the round-2 bytes.

## Opening, measured

- **Start, 01:25:06 IST, 2026-10-12 (`date`):**
  - W's HEAD was `ac0ad9b360e3463061ed840da6facce329066112`, with porcelain at 0 lines.
  - There were 70 ignored `.pyc` files: my 65 from round 1 and the maker's 5. I left them in place.
  - No containers named 5059; my scratch area was empty.
  - `git log e386bd203..ac0ad9b36` shows three commits: `1c2c3cecb`, `ce4a181fa`, `ac0ad9b36`.
- **The fresh export of `ac0ad9b36`:** `git archive` with the walled pathspecs excluded (exit 0) gave 1,758 files, and none of the three walled directories is present.
- **End, 01:31:10 IST:**
  - W's HEAD is still `ac0ad9b36`, porcelain 0, and the `.pyc` count is still 70. This round wrote nothing in W: every run used the export.
  - H's status is unchanged.
  - 0 containers named 5059. The export, its archive, my neutral cwd and my two compare files are deleted.
  - No `cd` in a chain, no variable named `path`.

## Items

**1. A1 — migration 0129's header.**
- **The facts, reproduced:**
  - At `e884b36e9`, `RECHECK-4-REPORT.md` opens "door 4701 (the as-of plan v5, round 5)" and its last line is `SAFE`.
  - `RECHECK-3-REPORT.md` opens "(the as-of plan v4, round 4)" and its last line is `REFUSED`.
  - `git merge-base --is-ancestor e884b36e9 main` exits 1. Main is `a2eed0dfb`, and no path on main matches `PLAN-DOOR-4701`.
  - PR-183 is on main at `PRESUMED_RULINGS.md:1872`, and its evidence is RECHECK-3. PLAN-V5 is in `e884b36e9`'s tree.
- **The SQL is unchanged.** The diff changes 0 non-comment lines. With comments stripped, the round-1 and round-2 files differ only by five blank lines.
- **Judgment: true, and it stays true once the file is immutable.**
  - "refused plan v4 in its round 4 and named the cure plan v5 carries (PR-183)" is fixed history in an append-only file on main.
  - "signed v5 SAFE in its round 5 (…RECHECK-4-REPORT.md at records commit e884b36e9 … not an ancestor of main at a2eed0dfb)" is anchored to a named commit, so it cannot go stale.

**2. A7 — who owns the 24 probes.**
- `FIXED` and `PROBES` are unchanged by round 2; the only change is the docstring's +6.
- **My own derivation, checked against the rules in `as_of.py`, agrees with `PROBES` on all 24:**
  - **Late arrival f4** (tick 3, E = −5 h). On the recorded axis: before, nothing is known with an effective time at or before −5 h, so none. At and after: f4. On the effective axis: at E − 1 µs f4 is excluded, so none. At and after: f4, because f1 sits at 0 h, beyond E.
  - **Backfill f5** (tick 4, E = +15 h). Recorded axis, before: f2 is greatest at 10 h, and f3 at 20 h is beyond E. At and after: f5. Effective axis, before: f5 is excluded, so f2. At and after: f5.
  - **Supersession f6 + tie f7** (tick 5, E = +10 h). Recorded axis, before: f2. At and after: f7, which wins the three-way tie at 10 h (f2, f6, f7) on seq. Effective axis, at 10 h − 1 µs: only f1 and f4 remain, so f1. At and after: f7.
  - **Correction c1 of f5** (tick 6, E = +15 h). Recorded axis, before: f5. At and after: c1 retracts f5, so f7 + c1. Effective axis, before: f5 is excluded by its own effective instant, so c1 meets no candidate and the answer is f7 with an empty proof. At and after: f7 + c1.
- **The hand's paragraph** (`STATE-2026-10-11.md:676`) is right on all four change points.
- **The maker's new paragraph states the ownership truly:** maker 5024 derived the table; the hand re-derived and owns it; the sealed lane's 24 are still SEALED — PENDING. The original label is unchanged and is now true.

**3. A9 — journey 5's two phrases.**
- **First phrase.**
  - Before: "**the first sentence above is no longer true of the tree.**"
  - After: "**the first sentence above was already inexact on main at `a2eed0dfb`** — `console/ledger.py`'s `read_ledger_as_recorded` lists a card's sealed entries by stored time, though it reconstructs no state — **and is false from this landing:**"
- **Second phrase.**
  - Before: "each answer carrying its release and event ids"
  - After: "each answer carrying its event ids and its release when the fact carries one (a manual override carries none)"
- **The override claim holds.** `route/apply.py:617–622` is `{"owner_ref", "override_reason", "overrides", "_actor"}`. The file's only `graph_release` lines are 509, 532 and 566, none of them in `override`.
- **The original four lines are byte-identical.** Lines 39–42 of the tip `cmp` against main's lines 39–42 with exit 0. Against main the file is +10 −0, with 0 removed lines.

**4. The second re-binding and entry 32.**
- **Digests.**
  - The tip's journey 5 hashes to `c2b50bc12b4767aaa63e4373c061238fa6f6f5e7cfb5d8139a317872a3264860`, which equals the tip's contract line.
  - Round 1's file hashes to `fe490f7e…`.
  - Against main, the contract moves only that one line (+1 −1).
- **`check_source`, run over the tip's journey 5 in the export:**

| contract used | result | exit |
|---|---|---|
| main's | `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py` | 1 |
| round 1's | the same refusal | 1 |
| the tip's (restored, `cmp` 0) | `check_source: the contract holds` | 0 |

- **Entry 32's appended bullet is complete:** the two phrases, the reason, the digest move, the refusal recorded before the hold, both doors OWED, and the revert.
- **It is append-only.** Round 1's 191,773 bytes are an exact prefix of the tip's file (`cmp` 0), and the diff is +1 −0.

**5. Anchors and modules.**
- **Anchors by the test's own expression:** 129 migrations, the last `0129_one_live_window_per_membership.sql`; ALWAYS 106, RLS 64.
- **Modules,** worker 5059, one per call, run from the export:

| module | result | finished |
|---|---|---|
| test_ac9_bitemporal | `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4291, 'retracted': 27, 'none': 706})` / `Ran 7 tests in 83.370s` / `OK` | 01:29:18 |
| test_journey_5_verifier_establishes | `Ran 1 test in 38.026s` / `OK` | 01:29:57 |
| test_migrations | `Ran 10 tests in 0.492s` / `OK` | 01:29:58 |
| test_suite_integrity | `Ran 6 tests in 45.708s` / `OK` | 01:30:45 |

## BLOCKING

**None.**

## Advisory

- **A1. The header cites a commit that may not be reachable from a public clone.**
  - No remote-tracking ref I hold contains `e884b36e9`; `git branch -r --contains` returns 0, and I did not fetch.
  - It sits only on the local branch `claude/checkpoint-continuation-20260923`.
  - The sentence stays true, but a stranger can follow it only if that records branch is published.
- **A2. The new docstring cites a file that is on no ref yet.**
  - `STATE-2026-10-11.md` is untracked in H; `git log --all` shows nothing for it.
  - Until the hand's records land, the citation resolves only on this machine.
  - The hand's paragraph also cites round-1 line numbers (`:120–131`, `:136–161`). After round 2's +6 lines, `FIXED` and `PROBES` start 6 lines later.
- **A3. Round-1 advisories this round did not touch still stand:** A2–A6, A8, A10 and A11, as the maker says.

## Could not verify

- Whether `e884b36e9` exists on the public remote. I did not fetch.
- CI and the full oracle. Not run, because the brief forbids it.
- Ruling 123's bypass question on both journey-5 digests. That is door 5069's mandate, not mine.

SAFE
