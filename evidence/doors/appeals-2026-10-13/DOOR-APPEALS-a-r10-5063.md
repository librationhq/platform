*Saved verbatim by the orchestrating hand from door 5063's round-10 SubagentHandback message (the small round on the appeals' records-only note commit 9d049f2f6: SAFE, no blocking item, three advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:25 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: the branch is pushed to origin as the backup on this signature; A1–A3 are left as named (A1 is the window's own refusal; A2 the header's list names the conflicting five, the note the six; A3 a note for re-derivers).*

# DOOR 5063, round 10: the appeals' round-13 note, `9d049f2f6` on `claude/appeals-recut-4976`

I am worker 5063, the ordinary door, and I built none of this. I worked report-only:
- I edited, committed, pushed and fetched nothing, and wrote nothing in H, W or the maker's package.
- My one `gh` call was a read.
- I ran no module and used no container.
- Every merge-tree ran on my own copies of the stand-ins' git directories under `<S>/5063/r10/`, which I deleted at close.

Times are IST from `date`: opened 02:19:07 and closed 02:24:05 on 2026-10-14.

**Verdict: SAFE.**
- Every sentence of the note holds against the bytes.
- The text is appended after the file's last line, and nothing above it moved.
- The order it gives is the hand's order of record.
- On the stand-in, "eight" and the window's "three" are both true of what each describes, and I reproduced both.
- The claim about the merge base holds by how a three-way merge works, and I witnessed it on the stand-in.

## Measured opening and close

| what | measured |
|---|---|
| W at open and close | HEAD `9d049f2f6b686cd5b13730629a3b6f7eb94cc283`; `status --porcelain --ignored` 0; upstream `edc2b102a` (the commit I signed in round 9) |
| `git diff --stat edc2b102a 9d049f2f6` | `exchange/CHECKER_CHANGES.md | 8 ++++++++`, `1 file changed, 8 insertions(+)` |
| commit `9d049f2f6` | parent `edc2b102a` |
| maker's stand-ins at open and close | `ma` `659efeedd`, `sa` `6ce902a62`, `sb` `8dbdf4ca3`; I read them with `--no-optional-locks` and copied them, nothing more |
| main | `89416c7b7`, "land: the rulings of 2026-10-13 join main — RULINGS-1 (rule 36; ruling 13) (#329)", by a `gh api` read |
| containers named 5063 | 0 |

## Mandate, item by item

**(a) Appended at the end, nothing above moved: true.**
- `git diff -U0` gives exactly one hunk, `@@ -1733,0 +1734,8 @@`, with 0 removed lines.
- `edc2b102a`'s register is a byte-prefix of `9d049f2f6`'s (`cmp` rc=0).
- The register grows from 1,733 to 1,741 lines and from 313,984 to 315,252 bytes. Line 1,733 was the last line.
- The person-data guard (the tip's own `pii.py`) found 8 added lines, of which 4 are non-blank: 0 line hits, joined `[]`, and 0 `@`. Its controls bite: a look-alike address gives `['email']`, and a fictional pair gives `[]`.

**(b) The landing order: true.**
- The note says: RULINGS-1 → R-1 → AC-10 (0130, entry 33) → STAGING-1 (0131, entry 34) → MB-1 (32a–32e, read as 35a–35e) → the appeals (0132) → EM-1 (37), with this unit read as **36**.
- That is the hand's order at `STATE-2026-10-11.md:1725`: "RULINGS-1 → R-1 (no register entry) → **AC-10 (33)** → **STAGING-1 (34)** → **MB-1 (35a–35e)** → **the appeals (36)** → **EM-1 (37)**". The handoff's first actions say the same (items 4–6 near the file's tail).
- "From door 5120's finding on AC-10" matches `:1725` ("Door 5120 REFUSED AC-10's package … B1").
- "That note's landing order left MB-1 out" is true. The round-12 note's order, at register line 1662, runs `659efeedd` → AC-10 → STAGING-1 → the appeals.
- MB-1's five headings over `a2eed0dfb` are `## 32a` … `## 32e`. This unit's are `## 32` and `## 33` (with nineteen `### 33` notes), so "entries 32 and 33 … read together as entry 36" names the right pair.
- Main is now `89416c7b7` (RULINGS-1), as the brief says.

**(c) "`db89321a7`, an ancestor of this branch since the round-5b re-cut": true.**
- `merge-base --is-ancestor db89321a7 9d049f2f6` gives rc=0.
- The branch's first commit on it is `728997bf7`, whose only parent is `db89321a7`. Its committer date is 2026-10-12 12:27:40 +0530, though its author date is 2026-10-11, because it was re-picked.
- `db89321a7` is an ancestor of round 5b's tip `3a45ca946` (rc=0). It is not an ancestor of round 5a's `f18b868ee`, round 4's `127cf5edf` or round 3's `d099d4a21` (rc=1 each).
- `claude/mb1-recut-5080` points at `db89321a7`.
- From `a2eed0dfb` to `db89321a7` there are 23 commits and 0 merges. From `db89321a7` to the tip there are 82 commits and 0 merges. `659efeedd` is not an ancestor of `db89321a7`.

**(d) The "eight" and the "three" are both true of what they describe** (`s/mt.py`, output in `s/mt-sb.txt`). I ran `merge-tree --write-tree --name-only --no-messages` with `merge.conflictStyle=merge`, as the window does (`free-tree-window-appeals.sh:215`), on my copies.

| stand-in | merge base | rc | tree | conflicted files |
|---|---|---|---|---|
| SB (MB-1 applied as one change) | none given (the plain base is `a2eed0dfb`) | 1 | — | 8: the three, plus `api/app.py`, `api/receipt_door.py`, journey 1, `test_member_door.py`, `web/src/ReportPage.tsx` |
| SB | `--merge-base=a2eed0dfb` | 1 | — | the same 8 |
| SB | `--merge-base=db89321a7` | 1 | `2385f9be9471…` | 3: `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `tools/stranger_sources.json` |
| SA (no MB-1) | `--merge-base=a2eed0dfb` | 1 | `690ebd66d093…` | 3 (the plain base is also `a2eed0dfb`) |

- On SB, `db89321a7` is not an ancestor of HEAD, so a plain merge uses `a2eed0dfb`. The note's "a plain merge from `a2eed0dfb` conflicts in eight files" is exact for SB, and it is the maker's control c15.
- `2385f9be9471` equals `dryrun-sb.txt:5`, and `690ebd66d093` equals the round-13 report's line 143.
- **What line 143 describes:** the window's `DRY_RUN SKIP_LEDGER` fallback on SA. On a base without MB-1, the window uses `a2eed0dfb` (window lines 185–190). With no MB-1 on main's side, only the three conflict.
- **The real run** refuses unless MB-1's register lines stand once and its ledger rows have moved. When they have, it uses `db89321a7`, and the conflicted set must be exactly the three (`:219`).
- **So "the landing's window therefore merges with `db89321a7` as the merge base" is true of the real path**, and both numbers are true of what they each describe.

**(e) "The migration stays 0132, since MB-1 adds none": true.**
- `git diff --name-status a2eed0dfb db89321a7 -- db/migrations` is empty, and nothing under `db/` changes.
- The last migration is `0128_the_reporter_is_asked.sql` at both commits.
- Over `db89321a7`, the appeals add only `A db/migrations/0132_the_appeal_count_has_an_index.sql`.

**(f) "Main's side of each file that only MB-1 changed is then MB-1's tip itself … with no conflict": true, by reasoning and on the stand-in.**
- **The reasoning:** a three-way merge with base B gives a file the tip's version whenever HEAD's version equals B's. MB-1 lands as one change applying `db89321a7`. For a file no other unit on main touched, main's blob after MB-1 is therefore `db89321a7`'s blob, which is exactly B with `--merge-base=db89321a7`. So the merge takes the appeals' version with no conflict, whatever further the appeals did to it. Under base `a2eed0dfb` the same file differs on both sides from the base, and overlapping hunks conflict. That is why there are eight.
- **The witness on SB:**
  - Of MB-1's 30 files, 27 sit at HEAD on `db89321a7`'s blob. The 3 that diverge are exactly the three conflicted files.
  - Of those 27, the appeals changed 6 further: `app.py`, `receipt_door.py`, `test_disposition_preflight.py`, journey 1, `test_member_door.py` and `ReportPage.tsx`. For each, HEAD==MB-1 tip, tip≠MB-1 tip, and the merged blob with `db89321a7` as base == the tip's blob: `True` ×6.
  - The other 21 merged to HEAD's blob: `True`.
- **Two caveats** (A1): this holds where MB-1's real landing carries `db89321a7`'s blobs, and SB is the maker's approximation of that landing.

**(g) "Resolved by round 12's rule": true in rule, generalised to the merge base.**
- **Round 12's rule** (`<S>/4976/resolve_4976.py`; round-12 report lines 23–31):
  - the register is the probe's side whole, one blank line, then the appeals' side;
  - the map is the probe's side, then regenerated;
  - the contract takes each bound line from the side that moved it.
- **`resolve_4976_r13.py` keeps the same three rules**, keyed to the merge base and asserting what each hunk drops:
  - the register is HEAD's whole plus the tip's addition over the merge base, which opens with its blank line, with MB-1's addition standing exactly once;
  - the map is HEAD's side, regenerated, with only count or Total lines dropped and migration rows kept;
  - the contract takes, per key, the side that moved it after the merge base, and refuses a key both sides moved.
- **`derive_4976.py` does not state the resolver's rule.** It only derives the two test copies of the window: the real-run harness and the damper sabotage.

**(h) The heading's rulings: apt.**
- "(maker 4976; rulings 64, 89 and 235)" are the register's own authority, and rounds 10 and 11 cite the same three:
  - 64 is "INSTRUMENT CHANGES LAND BY THE HAND UNDER A THIRD DOOR, A REGISTER, A REVERT PATH AND HIS DIGEST" (`RULINGS_2026-09-24.md:78`);
  - 89 is "THE LIGHTER PROCESS FOR EVERY LANDING; INSTRUMENT CHANGES KEEP THE BYPASS DOOR" (`:989`);
  - 235 is "The maker writes them inside the landing branch" (`RULINGS_2026-10-11.md:5`).
- The note re-binds nothing, so ruling 123, which round 12 cited for its contract reading, is rightly absent.
- The order the note states rests on the hand's record, which the note names ("from door 5120's finding"), not on a ruling.

**(i) The trailers: true, and no `Landing-Basis`.**
- `git interpret-trailers --parse` gives exactly two trailers:
  - `Co-Authored-By: Claude Opus 5.5` with the standard no-reply address;
  - `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`, which is this session's attribution.
- `Landing-Basis` count: 0. This is a branch commit, not a landing.
- The landing message's own trailer (the round-13 report's Decision 2) is outside this commit and outside this round.

## BLOCKING

**None.**

## Advisory

- **A1. (f) on the real main is a guarded prediction, not yet a measurement.**
  - SB stands in for MB-1's landing, built from MB-1's own staging on `659efeedd`. R-1 and the real RULINGS-1 bytes are not on it.
  - On SB, 27 of MB-1's 30 files sit on `db89321a7`'s blobs.
  - If MB-1's real landing moves one of the appeals' six further-changed files, the window refuses: its conflicted set must be exactly the three, and every clean merge must carry both patches. So the sentence cannot land false silently.
- **A2. Six files take the appeals' side, not five.** `test_disposition_preflight.py` is MB-1's file, changed further by the appeals and at MB-1's blob on SB. It merges cleanly under either base. The window header's list of five (`:10`) is the set that conflicts at `a2eed0dfb`. The note's sentence covers all six. Nothing is wrong; anyone reading the header's list should know it is not the full set.
- **A3. A conflicted tree's id depends on how the tip is spelled.**
  - My first SB merge-tree used the short `9d049f2f6` and gave tree `8ba985dd9a5f`. The window passes the full 40-hex sha, which gave `2385f9be9471`, the maker's figure.
  - The conflict markers carry the tip's label, so the ids differ.
  - Anyone re-deriving a quoted tree id must pass the tip exactly as the window does.

## Could not verify

- **MB-1's real landed bytes, its integration block, and R-1's and the real RULINGS-1's files** under the appeals' merge. The stand-ins approximate them; nothing landed is measured.
- **The window's full dry or real run:** I did not re-run them (no module runs this round). I reproduced only the merge-tree steps and the claims (a)–(i).
- **Door 5064's read of this note:** not observed.

**Disclosures.**
- No walled path was opened.
- The stand-ins hold the tree's walled files. I copied only their `.git` directories and never their work trees.
- Kept under `<S>/5063/r10/s/`: `mt.py`, `mt-sb.txt`, the two register copies, the eight added lines, and the tip's `pii.py` copy.

SAFE
