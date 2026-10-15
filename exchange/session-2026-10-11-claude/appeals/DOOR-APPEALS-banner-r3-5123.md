*Saved verbatim by the orchestrating hand from door 5123's round-3 SubagentHandback message (the banner door on the appeals' landing package after maker round 16, the cure c51a506d1 and the re-pin: SAFE, no blocking item, five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:16 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5123, round 3: the banner door on the appeals' landing package (maker 4976, round 16), the report the window carries

## What I read, round by round, and what each round decided

This opening names what I read. I am Claude Opus 5.5 (`claude-opus-5-5`, as my harness states it), worker 5123, and I built none of what I judged.

Every round was report-only:
- nothing was written in the hand's checkout (`<H>`) or in the unit's worktree (`<W>`, branch `claude/appeals-recut-4976`);
- there was no push, no `gh` write and no fetch into `<H>` or `<W>`.

Clocks are IST, read with `date`. Abbreviations:
- `<S>` is the session scratchpad, and `<L>` = `<S>/4976/land`;
- `<A>` = `<H>/exchange/session-2026-10-11-claude/appeals`.

**Round 1** ran 02:41:34–03:01:41 on 2026-10-14, on maker 4976's round-14 package (window `de30da73…`, tip `9d049f2f6`).
- **The verdict:** REFUSED on two sentences.
  - **B1:** the coverage sentence claimed a ruling-123 door read every round and a bypass door read every round.
  - **B2:** the message said each README lists every file with its last line.
- The report is carried as `DOOR-APPEALS-banner-5123.md`, sha16 `61c623d6b30b6728`.

**Round 2** ran 03:26:49–03:34:44 on 2026-10-14, on maker 4976's round-15 cure (window `7ee6cd2b…`, tip `9d049f2f6`).
- **The verdict:** SAFE.
  - Both sentences were cured clause by clause against the doors' headings and the contract's per-round diffs.
  - The register's two merge shapes were pinned, and both were reproduced on copies of the stand-ins SB and SB2.
- That report is saved in `<A>` as `DOOR-APPEALS-banner-r2-5123.md`. It is not in the carry (A4).

**Round 3** (this report) ran 21:54:03–22:14:07 on 2026-10-15, on maker 4976's round 16. That round:
- adds one commit, `c51a506d1`, curing the one red the gate met on main `fafca3cf0`;
- re-pins the package to it.

## STATE

- **Load** (1-minute): 3.79 at open and 4.52 at close.
- **`<W>`:** HEAD `c51a506d1f5706796eff6d10c181aad4f39e77d8`, and `status --porcelain --ignored` printed 0 at open and close. I read it with `--no-optional-locks` and nothing else.
- **`<H>`:** porcelain 0 at close. Its tip moved to `a417ff0d3` (the hand's commits) during my round.
- **GitHub (reads):**
  - main is `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`, "records: the rulings of 2026-10-14 join main — RULINGS-2 …(#337)";
  - over it sit `f3ed1644b` MB-1 (#336), `35ce008d8` STAGING-1 (#334), `4de20a160` AC-10 and `89416c7b7` RULINGS-1 (#329);
  - `branches/claude%2Fappeals-recut-4976` reads `c51a506d1f5706796eff6d10c181aad4f39e77d8`;
  - no open PR.
- **My own clone.** I made a bare clone of the GitHub repository under `<S>/5123/r3/`, referencing the local object store read-only.
  - `ls-remote origin` there printed `c51a506d1f5706796eff6d10c181aad4f39e77d8 refs/heads/claude/appeals-recut-4976` and `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5 refs/heads/main`.
  - Three sparse working clones came from it (`git sparse-checkout set --no-cone '/*' '!/sheets/' '!/exchange/founder-lane/' '!/exchange/sealed-lane/' '!*DOSSIER*' '!/crucible/ANSWERS*' '!.env'`). A `find` for walled names on disk printed `0`, and 43 index entries are skip-worktree. Their contents were never listed or opened.
  - Everything under `<S>/5123/r3/` was deleted at close (`test -e` printed `deleted`).
- **The package digests I read and sign**, all 23 rows of `<L>/SUMS-appeals.txt` recomputed with `bad: 0`:

| file | sha256/16 | lines |
|---|---|---|
| `SUMS-appeals.txt` | `3c54dd5fdd9d2167` | 23 rows |
| `free-tree-window-appeals.sh` (full `a3f03a7a0f5d093c9e7f1d0df1839b82c057fe4eea1c1eac4ca952c6d449db64`) | `a3f03a7a0f5d093c` | 444 |
| `land-msg-appeals.txt` | `587e1bf0df9266c3` | 76 |
| `banner-appeals.txt` | `15cb454f77a15e5b` | 1 |
| `log-entry-landing-appeals.txt` | `3371a0e1501595dd` | 6 |
| `README-doors-appeals.md` | `d334378a9a4a353e` | 73 |
| `README-makers-appeals.md` | `bba34d2207eeb462` | 42 |
| `resolve_4976_r15.py` (unchanged) | `d843ed4f1028971e` | 179 |
| the tip | `c51a506d1f5706796eff6d10c181aad4f39e77d8` | — |

- **What I rested on:** my own runs and reads. The maker's round-16 report (`<A>/M-APPEALS-4976-round16-report.md`, 143 lines, read whole) and its probes under `<L>/r16/` are claims. I used no probe of the maker's.
- **What I left alone:** I did not touch `<L>/clone5`. I read `<L>/land-capture-appeals.txt` and never wrote to it.

## The six items

**1. The delta is exactly the delta.**
- **One commit.** `git log --format='%H %P %s' 9d049f2f6..c51a506d1` gives one line: `c51a506d1f5706796eff6d10c181aad4f39e77d8 9d049f2f6b686cd5b13730629a3b6f7eb94cc283 fix: the contest form's raw body is read through an alias, so app.py stays out of the one-reader scan`.
- **One file.** `git diff --stat 9d049f2f6 c51a506d1` gives `packages/spine/api/app.py | 4 +++-` and `1 file changed, 3 insertions(+), 1 deletion(-)`.
- **The hunk:** `@@ -642,7 +642,9 @@ async def report_contest(receipt: str, request: Request)`:
  ```
  -    fields = parse_qs((await request.body()).decode("utf-8", "replace"))
  +    # `req`, not `request`: test_notice_templates.OnlyReader matches source text
  +    req = request
  +    fields = parse_qs((await req.body()).decode("utf-8", "replace"))
  ```
  The new lines are at the tip's `app.py:645–647`.
- **The test's two spellings** (main's `test_notice_templates.py:1793–1796`: `if "t.body" in p.read_text()` / `or "SELECT body" in p.read_text()`, then `self.assertEqual(readers, ["templates.py"])`). `grep -c -F` in `app.py` gives:
  - at `9d049f2f6`: `t.body 1`, `SELECT body 0`;
  - at `c51a506d1`: `0`, `0`;
  - at main `fafca3cf0`: `0`, `0`.
- **Across the production tree.** `git grep -l -F -e 't.body' -e 'SELECT body'` over `packages/spine/*.py` minus `packages/spine/tests` lists `api/app.py` and `notify/templates.py` at the old tip, and `notify/templates.py` alone at the new tip and on main.
- **The comment spells neither text.**
- **Behaviour is preserved.**
  - `req = request` binds a second name to the same `Request` object, and `await req.body()` is the same call on the same object.
  - `request` is not rebound, the docstring is unchanged, and the return line is unchanged.
  - What is read is the HTTP form body. The law guards template bodies, so the old match was a false positive of a text scan (A2).

**2. The law, reproduced by me on the real main.**
- **The merge, by the window's rule**, in two sparse clones of my own (HEAD = `fafca3cf0`):
  - **New tip:** `merge-tree --write-tree --name-only --no-messages --merge-base=db89321a77e298cbfa467c5c88e9bcd054e9a361 HEAD c51a506d1f5706796eff6d10c181aad4f39e77d8` exited `1`, conflicted `ARCHITECTURE_MAP.md` and `tools/stranger_sources.json`. The register merged clean.
  - **Then:** `read-tree -m -u`, then the pinned `resolve_4976_r15.py`, which printed "exchange/CHECKER_CHANGES.md: merged clean by git (no hunk); its bytes equal the rule's construction; dropped 0 lines; the result is HEAD's 1371 lines + the tip's 813 over db89321a7; MB-1's 203 lines once, its five headings once each". Then `git add` of the three, and `archmap --check`: "ARCHITECTURE_MAP.md is byte-equal to regeneration".
  - **27 paths staged**, with the work tree equal to the index.
  - **Old tip:** the same steps give the same two conflicted files.
  - **The two merged indexes** (`diff` of `ls-files -s`) differ in one line only: `packages/spine/api/app.py` at `bbd1ea7490c9…` (old) against `e415fb726876…` (new), each its tip's own blob.
- **Before each run:**
  - a precondition script (`find <S> -name 'land-capture-*.txt' -mmin -3`, skipping files tracked by a checkout, and `pgrep -f run_evals.py`) printed `captures grown in 3 min (untracked): 0` and `run_evals in ps: 0` every time;
  - then `uptime` in its own command. Every 1-minute reading was ≤ 5.53, so no wait was needed.
- **Each run** used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5123 PYTHONPATH=<my clone> python3 -P -m unittest …`.

| run (merged state on main `fafca3cf0`) | load before | result |
|---|---|---|
| `test_notice_templates.OnlyReader`, old tip `9d049f2f6` | 3.70 | `FAIL: test_ONE_production_module_reads_a_template_BODY (…OnlyReader…)`; `AssertionError: Lists differ: ['app.py', 'templates.py'] != ['templates.py']`; `- ['app.py', 'templates.py']`; `+ ['templates.py']`; `Ran 2 tests in 0.028s`; `FAILED (failures=1)` |
| `test_notice_templates.OnlyReader`, new tip `c51a506d1` | 3.58 | both `… ok`; `Ran 2 tests in 0.029s`; `OK` |
| test_appeals, new tip | 3.65 | `Ran 42 tests in 38.164s` / `OK` (22:00:18–22:00:57) |
| test_member_door | 5.53 | `Ran 6 tests in 18.984s` / `OK` |
| test_journey_1_member_reports | 5.49 | `Ran 1 test in 20.542s` / `OK` |
| test_journey_5_verifier_establishes | 5.11 | `Ran 1 test in 19.177s` / `OK` |
| test_damper | 4.12 | `Ran 58 tests in 20.689s` / `OK` |
| test_human_act_actor | 4.39 | `Ran 10 tests in 16.458s` / `OK` |

- Docker was up (`29.8.2`). Containers named 5123 numbered 0 before and after.
- **The real base, by the window's own predicates, read from `fafca3cf0` in my bare clone:**
  - last migration `0131`;
  - STAGING-1's heading literal once, and `## 36` 0 times;
  - no `evidence/*/appeals-2026-10-13` directory;
  - MB-1's 203 register lines once and its five headings `[1, 1, 1, 1, 1]`;
  - the ledger no longer cites `route:GET /api/reports/{report_id}`;
  - 0 bytes after MB-1's 203 lines, so the register merges clean (the TWO shape);
  - the plain merge from `a2eed0dfb` conflicts in 8 files.

**3. Every re-pinned figure against the bytes** (in my bare clone; these objects equal `<W>`'s):
- **Commit counts:** `rev-list --count a2eed0dfb..c51a506d1` gives `106` with 0 merges. `db89321a7..c51a506d1` gives `83`. `edc2b102a..c51a506d1` gives `2`.
- **Summed `diff --numstat --no-renames`:**
  - over `a2eed0dfb`: 48 files `{'M': 22, 'A': 26}` `+9949 -221`;
  - over `db89321a7`: 27 files `{'M': 22, 'A': 5}` `+4344 -102`.
- **`app.py`'s pair over `db89321a7`:** `247 5`.
- **What stays and what lies between:**
  - `--shortstat a2eed0dfb 051965c62` gives `48 files changed, 9862 insertions(+), 221 deletions(-)`, which stays.
  - `--shortstat 051965c62 c51a506d1` gives `2 files changed, 88 insertions(+), 1 deletion(-)`, made of `85 0 exchange/CHECKER_CHANGES.md` (77 + 8) and `3 1 packages/spine/api/app.py`.
- **The two shas in the five texts** (`<S>/5123/r3/shas.py`, every occurrence with context):
  - Every `9d049f2f6` that stayed is history: the round-13 note's commit (three times in the message), the red run's old tip, door 5063's round-10 range and "read `9d049f2f6`'s one added note", the round-13 report's tip, and the push of 2026-10-14.
  - Every tip reference names `c51a506d1`: the message's head sentence and range, merge-tree, "the window merges the tip itself", "on origin at c51a506d1", the banner, the entry and the doors README's "That branch's tip".
- **The pins.** `diff` of the round-15 window kept beside (`free-tree-window-appeals.r15.sh`, sha16 `7ee6cd2b71b25557`, the bytes I signed in round 2) against the current one shows `:21` (the "rounds 13 to 16" credit), `:42` (`TIP=c51a506d1f5706796eff6d10c181aad4f39e77d8` and its comment) and `:49–:53` (five pins). Each pin equals its file's sha256, and `PIN_RESOLVER` is unchanged.
- **SUMS.** I regenerated it by `sums_4976.py`'s own rule into my directory (a copy whose only change is the output path) and compared with `cmp`: rc `0`.

**4. The new sentences, word by word** (sentence diffs against the `.r15` copies, which hash to the bytes I signed in round 2: `70e719f4…`, `a5e80dd8…`, `e7d7b8cc…`, `ca1cda9a…`, `c8797c96…`).
- **The capture's quoted lines are verbatim.**
  - `land-capture-appeals.txt` (697 lines) has, under 8 spaces of indentation, `:672` "- ['app.py', 'templates.py']" and `:675` "+ ['templates.py']".
  - It also has `:668` "First list contains 1 additional elements.", `:678` "Ran 509 tests in 1125.602s", `:680` "FAILED (failures=1)", `:667` "✗ FAIL (exit 1)" under `spine-statespec`, and `:695` "== RESULT: RED ❌ ==".
  - Its `:84` reads "current with origin/main (fafca3cf0)".
  - It holds no other ✗ or failure line, so "the one red" is exact.
  - The capture names no test. The attribution rests on the identical lists and on my red run, which names `test_ONE_production_module_reads_a_template_BODY`.
- **"Lists differ: ['app.py', 'templates.py'] != ['templates.py']"** is verbatim in my red run.
- **The runs line** attributes its runs to "maker 4976, round 16, on a stand-in". That attribution is accurate. My own runs in item 2 establish the same results on the real merged state (A3).
- **The rest of the message's new sentences hold:**
  - "106 commits", "83 by maker 4976 (db89321a7..c51a506d1)" and "After it the branch adds two commits";
  - "9d049f2f6 is the register's round-13 note (+8 −0) …; door 5063 read it in its round 10";
  - "c51a506d1 is the cure of the one red the appeals' first gate met, on the merged tree at main fafca3cf0";
  - "packages/spine/api/app.py:645–647 reads the contest form's raw body through an alias, req, under a one-line comment naming the test, with behaviour unchanged (+3 −1)";
  - "The branch is on origin at c51a506d1", true by `ls-remote` above;
  - "+9,949 −221", "git diff 051965c62 c51a506d1 is +88 −1: the register's round-12 and round-13 notes (77 and 8 lines) and the cure (+3 −1)", "+4,344 −102", "packages/spine/api/app.py (+247 −5)";
  - the merge-tree line, and "the window merges the tip itself, c51a506d1".
- **The banner's new clauses** ("at `c51a506d1`", "+4,344 −102", "…and the cure of the one red the first gate met, `test_notice_templates`, an alias in `packages/spine/api/app.py`") hold.
- **The entry's new clauses** ("106 commits", "83", "+4,344 −102", "door 5063 alone read the round-13 note …; the branch's last commit, `c51a506d1`, cures the one red the first gate met (`test_notice_templates`; an alias in `packages/spine/api/app.py`)") hold.
- **No cut descriptor names an earlier cut as the one that lands.**
- **Ruling 241.** The only double-quoted spans added in any text are the three test-output lines. The banner, the entry and the READMEs add none, and nothing new is the founder's.
- **The hand's rule.** The message's doors block (from "The doors, in their reports' own words" to "The records, carried") and the doors README's "The refusals, as history" block are byte-identical to `.r15` (`diff` rc `0` each). The basis paragraph and the trailers are byte-identical (`diff` of the last four lines: rc `0`).
- **The makers README's "Not carried: … rounds 14 to 16"** is true: `<A>` holds the round-14, 15 and 16 reports, and `CARRY_FIXED` stops at round 13.
- **My fills of the message** (`__BASE_SHA__` = `fafca3cf0`, `__BANNER_DOOR__` = `evidence/doors/appeals-2026-10-13/DOOR-APPEALS-banner-r3-5123.md`):
  - placeholders `[1, 1]`, each fill once, and mapped back equal to `PIN_MSG` `587e1bf0…`: `True`;
  - `check_landing.py --message` (`<H>`'s, blob-equal to main's at `fafca3cf0`): rc `0`, "founder 2026-10-11 · ruling 252 …";
  - `interpret-trailers --parse` gives `Landing-Basis Claude-Session Co-Authored-By`;
  - the guard gives `['email']` raw and `[]` without its Co-Authored-By line, with "@" on line 76 only.
- **The banner,** wrapped by the window's own rule (78 columns, `> `): `lines 84 longest 78 bad [] @ 0 pii [] +85 -0`, the fill once.
- **The entry:** 6 newlines, opening "\n## ", 0 "@", guard `[]`.
- **The READMEs, filled:** guard `[]`, 0 "@", no placeholder left, rows 29 and 14, 0 account-name paths.

**5. The window's refusals still refuse.**
- **The stand-in.** The brief names `ma`, but `ma` is `659efeedd`, where the window refuses by design at `:183` (the maker's own run (a)). I ran on SB2 instead.
- **The clone.** My own sparse clone of `<L>/sb2-remote.git` (main `2cf4f9ee7`), referencing the local object store, with origin set to the GitHub URL and `url.<…/sb2-remote.git>.insteadOf` added. Porcelain 0, and it holds `c51a506d1` as a commit.
- **The window copy.** The pinned window writes its temporary directories under `<L>`, so I ran a copy whose `diff` against the pinned bytes is exactly two lines: `:253` and `:389`, the `mktemp -d` templates moved to `<S>/5123/r3/`.
- **The run:** `DRY_RUN=1 EXPECT_BASE=2cf4f9ee7 LANDMSG=<my filled copy> BANNER_DOOR=exchange/session-2026-10-11-claude/appeals/DOOR-APPEALS-banner-r2-5123.md` (a SAFE report outside the fixed names), at load 5.12, exited rc `0`. Its lines:
  - "merge: git merge-tree --merge-base=db89321a7 HEAD c51a506d1 -> tree 1875fcdcee52, conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json";
  - the resolver's clean-shape line, "HEAD's 1349 lines + the tip's 813";
  - "branch side over db89321a7: 27 files: 22 at the tip's blob, 2 clean merges, 3 resolved";
  - "test_migrations.py: one ALWAYS assertion, its literal 112 = measured 112 over 132 migrations (0001-0132, contiguous) = main's 112 (0132 adds none)";
  - "check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c";
  - 45 `carried:` lines (my refusal `61c623d6b30b6728`; the round-13 report `5af3231f58d8484e` with "pii ['email'] (the trailer address only)"; the makers README `bba34d2207eeb462`);
  - "staged: 72 paths = 27 branch-side + 45 carried records; no sealed path; the working tree equals the index";
  - "test_capability_ledger on the merged tree: Ran 3 tests in 0.600s OK";
  - "Would insert 84 banner lines + 1 blank (+85 -0)", "longest line 78 chars", "Would append 6 lines (+6 -0)";
  - "DRY RUN — every refusal passed …".
- **Cleanup:** no `dry.*` or `ledger.*` directory was left, and the clone's porcelain stayed 0.
- **The control, the message one word off** ("The banner door read these texts" → "…read the texts"): rc `1`, "REFUSE: the message differs from the pinned bytes beyond its two fills". This was on the copy, and again on the pinned window itself (`<L>/free-tree-window-appeals.sh`), with the same rc and string. It refuses at `:144`, before any write.

**6. Walls and the host, left as found.**
- `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env` were named in my sparse patterns and never written to disk or opened by me.
- **One exception, the window's own design:** the dry run's temporary `--shared` clone checked out the full tree under `<S>/5123/r3/`. I never listed or opened it, and the window's EXIT trap deleted it.
- **My writes** were only under `<S>/5123/r3/`, deleted at close.
- No `gh` write, no fetch into `<H>` or `<W>`, nothing touched in `<L>/clone5`, any capture or the branch on origin. 0 containers.

## BLOCKING

**None.**

## Advisory

- **A1. The texts do not say which checker read the cure `c51a506d1`.**
  - The basis truly names doors 5063 and 5064 at `edc2b102a`, and the README credits door 5063's round 10 with the note.
  - The production change in `app.py` after their signatures was read and run by this report only, and this report is the carried `BANNER_DOOR`.
  - One clause in the message would make that visible without opening the evidence.
- **A2. The cure works by keeping `app.py`'s text out of a source-text scan.**
  - It is behaviour-preserving, and the HTTP form body is not a template body. The scan's own docstring discloses that "it matches source TEXT".
  - The false-positive class remains for any future handler that writes `request.body()`.
  - Changing the law's spelling would be a checker change under ruling 64, for the law's owner, not this landing. The comment names the test, so the reason is on the line.
- **A3. Rule 38.** The message's new runs item ("by maker 4976, round 16, … red with 9d049f2f6 … green with c51a506d1; then test_appeals …") and its "(below)" claim rest on the round-16 report, which is not carried. The capture is not carried either.
  - This report reproduces both on the real merged state at main `fafca3cf0`, quotes the capture's lines with their numbers, and is carried, so the facts are retrievable at the commit; the round-16 attribution is not.
  - The makers README's "the texts rest on none of them" holds only in that reading.
  - Carrying the round-16 report, or citing this report for the runs, would close it.
- **A4. My round-2 report (SAFE on round 15) is not carried.** The window carries one `BANNER_DOOR`, and no text cites round 2, so there is no breach. The records landing could carry it as history.
- **A5. The brief's stand-in `ma` refuses by design** (last migration 0129).
  - The dry run I report is on SB2, through a two-line temporary-path copy.
  - The control also ran on the pinned bytes.
  - The maker reports its own SB2 and SB dry runs on the pinned window, exit 0 each, and I did not repeat them.

## Could not verify

- **The full oracle at the new tip on main `fafca3cf0`.** Only the gate measures it. I ran `OnlyReader` and the six named modules on my merged state, not the other shard modules, CI, or the window's real run (that is `clone5`'s, untouched).
- **The gate's failing test by name.** The capture does not print it. The identity rests on the identical lists and my reproduction by name.
- **The maker's probes and logs under `<L>/r16/`.** I did not read or rest on them.
- **This report as the hand saves it.** I wrote it with no email-shaped string, no home-directory or account-name path, no 43-character receipt-shaped run and no digest-claim line.

SAFE
