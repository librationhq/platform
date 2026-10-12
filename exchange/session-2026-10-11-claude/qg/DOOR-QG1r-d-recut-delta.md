# DOOR QG-1r-d: the re-cut delta (worker 4903)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Who checked.** Delta door, worker 4903. I worked read-only and built none of this. **When.** I finished at 05:44:50 IST on 2026-10-11, read from `date`. I did not clock the start. **How.** Every read went through git objects in `/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883`. No fetch, no test, no container, and no writes outside `scratchpad/4903/`. `git rev-parse` (rc 0) gives `claude/qg1r-code-4883` = `09b93092b9bc9cd0…` and `claude/qg1r-session-guard-4883` = `b6b0eef4f4636045…`.

## Mandate, item by item

1. **The code trees match.** `git diff --quiet b6b0eef4f 09b93092b -- packages/ web/` exits 0. I wrote `--stat` against `a2eed0dfb` to a file for each tip (rc 0 and 0), and `cmp` exits 0. The last line of each is "14 files changed, 919 insertions(+), 183 deletions(-)".

2. **Only the binding directory is under exchange/.**
   - `git diff --name-only a2eed0dfb 09b93092b -- exchange/` lists exactly the four `exchange/qg1r-binding-2026-10-11/` files.
   - The whole branch touches 18 paths. A grep for any path outside `packages/`, `web/` and the binding directory exits 1, so there are none.
   - `ls-tree -r 09b93092b -- exchange/ | grep -c qg1-` gives 0, and the four named directories also give 0.
   - `diff-tree --name-only` (total/exchange):
     - The re-cuts: `1624cb220` 9/0, `3953e142c` 4/0, `4a547bfbc` 1/0, `cb5f3e7b7` 1/0.
     - The old replays carried 16 + 14 + 7 + 7 = 44 `exchange/qg1-*` paths.
     - None of the 12 commits touches anything outside `packages/`, `web/` and `exchange/`.

3. **The binding bytes are the ones door 4895 rated.**
   - `git diff --quiet d87ac506f 35245baf1 -- exchange/qg1r-binding-2026-10-11` exits 0.
   - sha256[:16] at `35245baf1`: HANDOFF `0944689300216f11`, POSTIMAGE `74d8b039ba838383`, forward `63207c668e107c01`, inverse `5b640939738c8600`. These equal door 4895's rows 45–48.
   - The other three files do not change between `35245baf1` and `09b93092b` (exit 0).
   - The 14 postimage digests equal the sha256 of their blobs at `09b93092b`: 14 of 14, each `cat-file` rc 0.

4. **The correction is append-only and true where it maps.**
   - `git diff --numstat 35245baf1 09b93092b` gives `47 0` on HANDOFF.md, the only file changed. The hunk is `@@ -160,3 +160,50 @@`, a pure addition. I read it whole.
   - All nine superseded→re-cut rows match by subject, from `git log --reverse --format='%H %s'` on both branches. Each "what" column is true; for example, `89a38f241`'s subject names `b2dc6b289`.
   - Also true:
     - the base is main `a2eed0df` (merge-base);
     - `git diff --quiet b6b0eef4f 35245baf1 -- packages/ web/` exits 0;
     - the postimage and both diffs are unchanged.
   - The six places it says cite `c7fd906c8` are exactly the six lines `git grep -n` returns at `35245baf1`: 5, 25, 33, 36, 96 and 111.
   - My scanner imports main's `pii.py` and uses EMAIL, PHONE, DIALLING_URI, FICTIONAL_LOCAL_PHONE and `non_fictional_pii`. It adds regexes for account paths, the account name, temp and scratchpad paths, `~/`, hostnames, credentials and walled names. On the 47 lines it found **0 hits**.

5. **The four re-cuts.**
   - **Messages:** `diff` of each old replay message against its re-cut shows additions only (`23a24,32`, `25a26,34`, `22a23,31`, `21a22,30`). What is added is the "Re-cut 2026-10-11 …" paragraph and its path proof, before the blank line and the two trailers.
   - **Authors:** `%an|%ae|%ad|%aI` is equal for all four pairs, and for all nine pairs.
   - **Path-only patch-ids:** each output was captured to a file first, so every status is visible (rc 000 each).

| Codex original | original's patch-id | old replay | re-cut |
|---|---|---|---|
| `438d4acfd` | `667563f062f4…` | same | same |
| `9af00f684` | `0746e4cdd700…` | same | same |
| `e41e0ff92` | `9b9d8e4f7f44…` | same | same |
| `a77776208` | `b1bb07675b5b…` | same | same |

6. **Five clean cherry-picks, not six.**
   - `739af6067`, `ba7fef1a2`, `d0b0c59c0`, `8e0f57031` and `35245baf1` each have a whole-commit patch-id equal to their source's: `c52612f78ef72f8a`, `55635f1631e944b2`, `a63bc66df3e6c272`, `3b8caa4b423a4649`, `944d5a1c519279f4` (rc 00 each). Their messages are byte-identical (`cmp` 0).
   - The tenth commit, `09b93092b`, is new and has no old counterpart; I judged it under item 4.
   - There are no merge commits (count 0).

7. **What the ten messages disclose.**
   - The scanner hit 10 lines, one per message. Each is the exact `Co-Authored-By: Claude Opus 5.5 <noreply@…>` attribution trailer (1 per message). `interpret-trailers --parse` reads `Claude-Session` and `Co-Authored-By` on all ten.
   - No account path, temp coordinate, hostname, credential or walled name.
   - **Identities, by class:** there are two distinct emails across author and committer.
     - 9 commits are authored, and all 10 committed, by the repository owner's own git identity. That is a real person's identity, the same one that authored 948 commits on main (`git log --format=%ae a2eed0dfb | grep -c -F -x`).
     - 1 commit (`1624cb220`) is authored by a Codex agent label on an allowed fictional domain (`pii.ALLOWED_DOMAINS`). It has authored 0 commits on main.

## BLOCKING

**None.**

## Advisory

- **A1. The re-cut swapped the order of the last two old commits, and nothing says so.**
  - Old order: `c7fd906c8` → `d87ac506f` (binding) → `b6b0eef4f` (sms). New order: `d0b0c59c0` → `8e0f57031` (sms) → `35245baf1` (binding). `35245baf1`'s parent is `8e0f57031` (`%P`).
  - `8e0f57031`'s unchanged message says "Red before (d87ac506f)". The correction maps `d87ac506f` to `35245baf1`, which is now that commit's descendant. The code is the same (`git diff --quiet d87ac506f d0b0c59c0 -- packages/ web/` exits 0), so the red still holds, but the mapped sentence reads wrong.
  - HANDOFF:5–6, read with the substitution, says the digests were "read at `35245baf1`; this directory is committed after it". But `35245baf1` is the directory's own commit.
  - The cure is one appended sentence, or one line in the landing message. No code changes.
- **A2. The re-cut messages keep the replay's sentence "Every hunk is byte for byte, its evidence directory exchange/qg1-…/ included".** Examples are `1624cb220` lines 5–6, and the same in the other three. Only the appended paragraph corrects it. That is the shape the brief asked for, but no record should quote the first sentence alone.
- **A3. Superseded shas remain in the new messages.**
  - `3953e142c` cites `ea89861cb`; `cb5f3e7b7` cites `ccd8faf91`; `ba7fef1a2` cites `89a38f241`; `d0b0c59c0` cites `0b8d8f162`; `8e0f57031` cites `c7fd906c8` and `d87ac506f`; `35245baf1` cites `c7fd906c8` three times.
  - Only the HANDOFF table resolves them. The old branch exists here only as a local ref (`for-each-ref`); I did not establish whether it is on the remote.
- **A4. The correction and the four re-cut messages cite `exchange/session-2026-10-11-claude/qg/DOOR-QG1r-disclosure.md`.** It is absent at `09b93092b` and on main (`ls-tree` count 0). This is the unresolvable-reference class door 4895 named at A6, and it resolves only if that record lands.
- **A5. A small wording drift.** The correction says the 15 files are "pinned by clean records". Door 4895's B2 shows #9, itself LEAVE OUT, pins seven of them. The door's own heading uses the same shorthand.

## Could not verify

- **The correction's measurements at `35245baf1`:** the frozen caller exiting 1, test_stranger at 1.516s with 44 errors, the scratch export going OK, and the inverse diff giving `5ad0f492…`. I ran no test and applied no diff.
- **The remote state of either branch.** I fetched nothing.
- **That the four Codex originals are the true originals.** I took them as the messages name them.
- **My own slips, none of which reaches this report.**
  - One command printed the two author names to my console.
  - Two count pipelines (`git log | grep -c`) hid `git log`'s exit status; their outputs were non-empty and consistent.
  - The 47-line extraction's pipestatus was `0 0 0 0`.
- **The report file was not saved.** I did not try to write it: my system prompt tells a door to write nothing in any worktree and the harness forbids report `.md` files. The root can save this text verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/qg/DOOR-QG1r-d-recut-delta.md`.

SAFE
