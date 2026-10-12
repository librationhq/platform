*Saved verbatim by the orchestrating hand from worker 4998's structured hand-back through the Workflow runner (DOOR-OP2-c, ruling 123's second door; run wf_0970af78-53a, agent a1ee03a7776ade31f; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:31 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4998: ruling 123's second door over OP-2's re-binding of journey 2 (`claude/op2-bind-4977` at `cd6d23a80`)

*Door 4998 (Opus 5.5). Report-only, and I built none of what I judge here. Opened Sun Oct 11 16:14:33 IST 2026 and closed Sun Oct 11 16:21:59 IST 2026; both times are from `date`.*

## What I read, what I ran, and the state before and after

- **Subject.**
  - Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/op2-bind-4977`.
  - Branch: `claude/op2-bind-4977`.
  - HEAD: `cd6d23a80893178667acbf33be5b69757ef103f4`, over `main` at `a2eed0dfb42a3416b5ef437168285d245d555c81`. `git merge-base main HEAD` prints `main`'s sha.
  - Two commits, from `git log --format='%H %P %s' main..HEAD`:
    - `131a56ae7` (parent `a2eed0dfb`): "op2: a page's answer is bound to the seat it was addressed to".
    - `cd6d23a80`: "op2: re-bind journey 2 in the named replay; register entry 32". `git show --stat` shows 2 files, +18 −1: `exchange/CHECKER_CHANGES.md` 17/0 and `tools/stranger_sources.json` 1/1.
- **Before** (16:14:33 IST):
  - `git status --porcelain | wc -l` printed `0`.
  - `git rev-parse HEAD` printed `cd6d23a80893178667acbf33be5b69757ef103f4`.
  - `docker ps -a --filter name=4998 --format '{{.Names}}'` printed no names, with rc=0.
- **After** (16:21:59 IST):
  - Porcelain lines: `0`. HEAD: `cd6d23a80893178667acbf33be5b69757ef103f4`, unchanged.
  - Containers whose name carries 4998: `0`, by the same `docker ps` filter counted with `wc -l`.
  - I repeated `git status --porcelain` and `docker ps` without pipes. Both printed nothing, with rc=0.
- **What I read:**
  - `exchange/THE_HANDOFF.md` §8, including 8.8.
  - Ruling 123 (`exchange/RULINGS_2026-09-30.md:15–19`).
  - Ruling 235 (`exchange/RULINGS_2026-10-11.md:5–7`), and ruling 248 in the same file, whose reading is "the journey-2 re-binding is the maker's under ruling 235".
  - The maker's report, all 84 lines.
  - The diff of the journey file from main to tip, in full.
  - The tip's journey file at lines 100–330, 405–600 and 770–870.
  - `tools/stranger.py:1–60` and `:120–180`.
  - `packages/spine/tests/stranger_capture.py`: `REQUIRED` (`:19–28`), `digest` (`:181–182`) and `Capture.__init__` (`:271–292`).
  - Register entry 32, whole.
  - The diffs of `console_api.py` and `paging.py`. I read these only to judge what the journey's changed assertions exercise; the product is the ordinary door's to judge.
- **What I ran:** each run is listed under its mandate item below. The only test module I ran is `test_stranger`, once.
- **Scratch.**
  - Location: `/private/tmp/claude-501/4998/`, the path the brief names. This is not the session scratchpad that the standing prompt names; the brief's path is named for the worker.
  - Contents: three throwaway scripts, a tip export and a scratch clone.
  - Deleted at 16:21 IST: `rm -rf` returned rc=0, and `ls` then printed "No such file or directory".
- **Walls.**
  - I opened no walled path.
  - `git ls-tree -r --name-only HEAD | grep -c -e DOSSIER -e '^crucible/ANSWERS' -e '\.env$' -e '^sheets/' -e '^exchange/founder-lane/' -e '^exchange/sealed-lane/'` counts **43** tracked names under the walled patterns. That is a count of names only; no contents were read.
  - The export was extracted with one `tar --exclude` per walled pattern. The clone was checked out under a `sparse-checkout --no-cone` pattern that excludes the same paths.
  - Afterwards, a `find` for the walled names printed `0` on disk in each of the two.

## The second door's answer

**NO.** This re-binding does not bind unreviewed bytes, and it does not weaken the instrument:

- The one moved digest is the sha256 of the journey file's bytes at the tip, and I read every changed line of that file myself.
- Nothing else in the contract moved.
- The instrument's three code files are byte-identical to `main`.
- The journey keeps every assertion it had: two change to the new truth, three are added, none is removed.
- The caller refuses `main`'s index on the tip's tree and passes with the tip's index.

**Verdict: SAFE.**

## The mandate, item by item

### (1) Every changed line of the journey file, main → tip

- **Size:** `git diff --numstat main HEAD -- packages/spine/tests/test_journey_2_operator_accepts.py` prints `41 9`, matching the maker's "41/9".
- **Every hunk, read:**
  1. **The opening story paragraph.** The dispatcher "is refused the page, which only the on-call it names may answer (OP-2, ruling 248 of 2026-10-11); the on-call answers it". The story then continues as before.
  2. **The fixture sentence** now reads "plus one on-call contact, its seat, and one extra seat".
  3. **Row ② of the legs table.**
     - The property is now "the seat the page names, the on-call, answers it".
     - The refusal is now "another seat's answer is 403 and writes nothing (OP-2); a second answer is 409; …". The rest of the row is unchanged.
  4. **A new docstring paragraph after "Not sabotaged…"**, the maker's OP-2 note. It says the dropped route seat check "is RED at the dispatcher's 403", and that the store's backstop is `test_paging`'s witness "since no journey calls the store directly". `git grep -n acknowledge_page HEAD -- 'packages/spine/tests/test_journey_*'` printed nothing (rc=1), so no journey calls the store directly.
  5. **`setUpClass`.**
     - The comment changed.
     - One new `INSERT INTO spine.operators`: tenant `T1`, handle `ONCALL` (= `"loop-oncall"`, `:195`), display name `'Loop On-Call'`, and the living loop's test password hashed with `crypt`. All of it is fictional; there is no person-data.
  6. **Leg ④.**
     - The comment changed.
     - The 422 for `{"by": ABSENT}` is unchanged.
     - The dispatcher's `{}` is now asserted to be **403**.
     - The page row's `(acked_at, acked_by)` is asserted to be `(None, None)`.
     - The number of staged `page.acknowledged` events for that page is asserted to be `0`.
     - Then `_sign_in(ONCALL)`, after which `answered.json()` must equal `acknowledged_by: ONCALL`.
     - The 409 assertion on a second answer has the same bytes as before; the on-call now posts it.
     - Finally, `_sign_in(DISPATCHER)` restores the seat the rest of ④ uses.
  7. **Leg ⑥.** In the exact sorted list, `("A", "page.acknowledged", *seat)` becomes `("A", "page.acknowledged", "human", ONCALL)`, where `seat = ("human", DISPATCHER)`. It is still one `assertEqual` over the whole list, which the file describes as "None missing, none extra".
- **Syntax-tree count.**
  - Definition: every `self.assert*` call, found by walking the syntax tree, unparsed, and compared as multisets between `git show main:` and `git show HEAD:`.
  - Counts: **96 at main, 99 at tip.**
  - **2** calls exist only at main. They are the two old forms of the changed assertions: `answered.json()…DISPATCHER`, and the ⑥ list with `*seat`.
  - **5** calls exist only at tip. Two are the same two assertions in their new forms (`ONCALL`). Three are new: `not_mine.status_code, 403`; `cur.fetchone(), (None, None)`; and `cur.fetchone()[0], 0`.
  - **None removed.** This agrees with the register's "two base assertions change … three assertions added".
- **Scan of the added lines.**
  - Command: `setopt pipefail; git diff -U0 main HEAD -- <journey> | grep -E '^\+' | grep -c -i -E 'skip|return|try:|except|mock|expectedFailure|os\.environ|import'`.
  - It printed `0`. The pipeline's rc=1 is grep's no-match; a separate pipeline over the same diff returned rc=0.
  - No import line changed.
  - Lines containing `capture.` (`grep -c 'capture\.'`): **4 at main and 4 at tip**. The stranger capture calls are untouched.
- **Judgment.**
  - The page leg is stricter than at `main`: another seat is refused and nothing is written, then the addressed seat answers.
  - The second-answer 409 still reaches the store's `acked_at IS NULL` predicate. The route's new 403 (`row[0] != operator.handle`, in `console_api.py`) passes for the addressed seat.
  - Nothing in the file skips, mocks or narrows a check.

### (2) The index, `tools/stranger_sources.json`

Method: a `python3 -I` script reads `git show <rev>:tools/stranger_sources.json` and parses it with `json.loads(object_pairs_hook=…)`, recording duplicate keys at every level. It then compares each `files` digest with `sha256(git show <rev>:<name>)`.

| | main `a2eed0dfb` | tip `cd6d23a80` |
|---|---|---|
| top-level keys | `reviewed_base, required_ids, files` | same, same order |
| `files` entries | 14 | 14 |
| `required_ids` | 6 | 6 |
| duplicate keys, any level | 0 | 0 |
| digests ≠ their own tree's blob | 0 | 0 |

- **`reviewed_base`** is equal at both (`ac26388c`).
- **`required_ids`** are equal, order included.
- **The file key list** is equal, order included.
- **Moved digests: 1.** Journey 2 moved from `d9a7c75e` to `a7db1e33`.
  - Its sha256 at main is `d9a7c75e87c6287c`, at `131a56ae7` is `a7db1e33b72fbe55`, and at the tip is `a7db1e33b72fbe55`.
  - So the binding equals the bytes at both the code commit and the tip.
- Of the 14 bound names, journey 2 is the only one among the 11 files in `git diff --stat main HEAD`.
- `131a56ae7`'s index is byte-equal to `main`'s. That commit alone therefore has 1 mismatch (journey 2), an intermediate red state; see A1.
- The tip index's sha256 is `a1fd1d11748545e4`, equal to the maker's figure.

### (3) The caller, driven in a scratch export

- `check_source` is defined at `tools/stranger.py:132`. `Refused` and `digest` live in `stranger_capture.py`; see A2.
- **The export.**
  - `git -C <worktree> archive --format=tar -o /private/tmp/claude-501/4998/tip.tar HEAD` returned rc=0.
  - Extraction with the walled excludes returned rc=0. The walled count on disk was 0, and the tar was removed.
- **The driver.**
  - Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4998 PYTHONPATH=<export> python3 -P <driver> <export>`.
  - It imports `tools.stranger` from the export, asserting that its `__file__` is under the export, and calls `stranger.check_source(root)`.
- **`main`'s index on the tip's tree.** The index file's sha256 was `5ad0f49208a54015`, written with `git show main:tools/stranger_sources.json >` into the export. Output, verbatim:
  `check_source: REFUSED: packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py` (rc=1).
- **The tip's index restored** (sha256 `a1fd1d11748545e4`). Output: `check_source: PASS, files: 14` (rc=0).

### (4) The reverts, driven in a scratch clone

- **The clone.**
  - `git clone --quiet --no-checkout <worktree> /private/tmp/claude-501/4998/clone` returned rc=0.
  - `sparse-checkout set --no-cone`, excluding every walled pattern, returned rc=0.
  - `checkout -b door4998-scratch cd6d23a80…` returned rc=0, with 0 porcelain lines.
  - Walled names on disk: 0.
- **The entry's own revert line, driven.**
  - Command: `git -C <clone> revert --no-edit cd6d23a80 131a56ae7`, rc=0.
  - It made two scratch commits: "2 files changed, 1 insertion(+), 18 deletions(-)" and "9 files changed, 40 insertions(+), 194 deletions(-)".
  - `git diff --quiet a2eed0dfb… HEAD` returned rc=0, so the tree is `main`'s tree.
  - The journey file's sha256 is `d9a7c75e87c6287c`, and the index binds `d9a7c75e87c6287c`.
  - `check_source: PASS, files: 14` (index sha256 `5ad0f49208a54015`, rc=0).
  - **Green.** The entry's "the contract then binds `d9a7c75e…` again" holds.
- **A lone revert of `cd6d23a80`, driven.**
  - On a fresh branch at `cd6d23a80`: `git -C <clone> revert --no-edit cd6d23a80` returned rc=0 ("2 files changed, 1 insertion(+), 18 deletions(-)").
  - Output: `check_source: REFUSED: packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py` (rc=1).
  - **Red.** It fails closed and binds nothing.
  - **The entry does not say so.** Its revert line reads, verbatim: "`git revert` of this entry's commit, then of `131a56ae7`; the contract then binds `d9a7c75e…` again. Not run." The maker's report gives only the joint command, `revert --no-edit cd6d23a80 131a56ae7`. See A1.

### (5) `test_stranger`, once, against the worktree

- Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4998 PYTHONPATH="/Users/deepankerseth/Work/.libration-platform-worktrees/op2-bind-4977" python3 -P -m unittest packages.spine.tests.test_stranger`.
- It ran from 16:19:43 to 16:19:48 IST.
- Result: `Ran 34 tests in 5.617s`, `OK`, rc=0.
- The shell's working directory was not the worktree; see A3.

### (6) The instrument's code, main → tip

- `git diff --quiet main HEAD -- tools/stranger.py packages/spine/tests/stranger_capture.py packages/spine/tests/test_stranger.py; echo "instrument diff rc=$?"` printed `instrument diff rc=0`.

### Ruling 123's five conditions, as measured at 16:21 IST

1. **An ordinary door on the changed file:** door 4996 is running concurrently. I have not seen its verdict; see Could not verify.
2. **A second door's written answer:** this report. **NO.**
3. **One digest per changed bound file:** one, journey 2's. Journey 2 is the only bound file that changed.
4. **The refusal recorded first:**
   - The entry quotes the refusal at 15:22:56 IST and `PASS` at 15:39:46 IST.
   - The commit times, from `git log --date=local`, are `131a56ae7` at 15:39:27 and `cd6d23a80` at 15:40:26. They are consistent with those times.
   - I reproduced the refusal's sentence, but not its time.
5. **A register entry, a revert path and the digest:** entry 32 is present, and its revert path was driven to green. The digest is "the next digest after the landing", which is still owed.

## BLOCKING

**None.**

## Advisory

- **A1. Entry 32's revert line does not say what a lone revert of its own commit leaves.**
  - Driven above: a lone revert of `cd6d23a80` leaves `check_source` refusing journey 2. That is red; it fails closed and binds nothing.
  - The tree at `131a56ae7` alone is in the same red state, because its index is byte-equal to `main`'s. A rebase-merge landing would put that state on `main` between its two commits.
  - Earlier entries name such states. For example, `exchange/CHECKER_CHANGES.md:410` at the tip says "reverted WITH or AFTER entry 22's element, never before it"; see also `:607` and `:664`.
  - Suggested wording: "with `131a56ae7`, never alone: a lone revert of this commit reds `check_source` on journey 2 (door 4998, driven)".
  - The shas the entry names are the branch's, and a rebase landing changes them. `CHECKER_CHANGES.md:12` says so for its own entry; entry 32 says it only of its number.
- **A2. Two errors in the brief that dispatched me. Wording only; neither changed what I measured.**
  - `check_source` is defined in `tools/stranger.py:132`, not in `packages/spine/tests/stranger_capture.py`; that file defines `Refused` and `digest`.
  - The brief says "`exchange/RULINGS_2026-09-30.md:15` names 147". In fact line 15 is ruling 123's own heading. "147" appears at line 10, as "147 product commits", and ruling 147's heading is at line 174.
- **A3. `test_stranger` ran with my shell's working directory at the primary checkout, not inside the subject worktree.**
  - The brief says to run "from" the worktree and forbids a `cd` inside a command chain. The harness resets the working directory on every call, so both cannot hold.
  - The code that ran was the worktree's:
    - With the same environment, `python3 -P -c` printed `test_stranger.__file__` under `op2-bind-4977`, and `stranger.ROOT` as `/Users/deepankerseth/Work/.libration-platform-worktrees/op2-bind-4977`.
    - A grep for `getcwd`, `Path('.` and `cwd=` in `test_stranger.py` and `tools/stranger.py` printed nothing.
  - The primary checkout's porcelain is the same five lines as the session-start snapshot.
- **A4. `reviewed_base` stays at `ac26388c` beside newer bound bytes. This is an existing, disclosed ceiling that entry 32 does not carry forward.**
  - The whole contract enters every replay's `provenance` event and its `source_id` (`stranger_capture.py:274`, `:288`).
  - Register line `CHECKER_CHANGES.md:409` records door 4704's A1 on this.
  - Entry 32 says only "untouched".
  - It is not a weakening. Outside the evidence and exchange records, `git grep -n reviewed_base HEAD` (walls excluded) finds the field only as the value at `tools/stranger_sources.json:2`, so no code reads it by key.
- **A5. A pre-existing gap, not introduced here: `check_source` parses the index with a plain `json.loads` (`tools/stranger.py:133`).**
  - A duplicate key would therefore resolve silently, with the last value winning.
  - Neither index has a duplicate: the count is 0 by `object_pairs_hook` at both main and tip.
- **A6. A sentence outside the bound set is now false. The maker discloses it.**
  - `exchange/CAPABILITY_LEDGER.md:232` at the tip still says "any witnessed seat may answer a page addressed to the on-call contact (no seat binding)".
  - The ledger is not one of the 14 bound files.
  - `git grep -n -i 'seat binding' HEAD -- exchange/CAPABILITY_LEDGER.md packages/spine/tests/test_capability_ledger.py` prints only the ledger line. The ledger test, one of the required ids, therefore does not read that phrase.
  - The maker says the correction is owed to the records unit. It is door 4996's to weigh.

## Could not verify

- **Door 4996's verdict on the changed file (ruling 123's first condition).** I have not seen it.
  - My NO covers the bytes `a7db1e33b72fbe55…`. If the file that lands differs, this NO does not cover it, and a fresh second door is owed.
  - `check_source` would refuse such a difference, so the instrument fails closed.
- **Journey 2 itself.** I did not run it: it is not in my mandate, and it needs Docker. These remain the maker's claims, unreproduced by me:
  - "journey 2 `Ran 1 test` OK";
  - red first, "`AssertionError: 200 != 403`";
  - the route-check sabotage, "`AssertionError: 409 != 403`". This one is also written into the bound docstring as "measured by its maker on its own branch".
- **The times of the maker's `check_source` calls** (refused at 15:22:56, `PASS` at 15:39:46). I reproduced the refusal's sentence and the pass, not the times. The commit times are consistent with them.
- **Whether the harness guard admitted the maker's edit of `tools/stranger_sources.json`.** Ruling 235's reading expects that, and the maker reports "the guard did not refuse my edit". It happens in the harness and cannot be seen in the bytes.
- **Integration.** I measured only against `a2eed0dfb`. If the branch is rebased onto a `main` where journey 2 or the index has moved since then, the digest must be measured again.
- **The scratch clone after the joint revert.** I established green there by `check_source` and by the tree being equal to `main`'s. I did not run `test_stranger` or any other module in the clone.
- **Everything outside this door's question.** The product, the web suite, the other changed test files, the 30-minute acceptance and the ledger row are not judged here. I read the diffs of `console_api.py` and `paging.py` only to judge what the journey's changed assertions exercise.

SAFE