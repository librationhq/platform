*Saved verbatim by the orchestrating hand from maker 5021's round-7 SubagentHandback message (AC-10: door 5074's A-r6-1 lines on the branch at `436acf0de`, and the landing package under `<S>/5021/land/`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 19:38 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021: AC-10 round 7, on `claude/ac10-crash-5021` in `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`.

Part 1 is done in one comment-only commit, and the landing package is built in `<S>/5021/land/`. The window's dry run passes on a stand-in main that includes the 2026-10-13 rulings file, and its real run into a throwaway copy inserted the expected bytes. Three things need your decision before use: the Landing-Basis date, the records rule 38 asks to be carried, and one added stand-in commit. They are under "Not done, or done differently".

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- Start, 19:14:53 IST: HEAD `77b93485c`, porcelain 0, 0 containers named 5021.
- Close, 19:35:20 IST: HEAD `436acf0de088b2cdb89fe19282585a3f3b969813`, `status --porcelain --ignored` 0, 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` write, nothing written in H, no module runs. I read both round-6 door reports whole.

## Part 1 — the round-7 commit `436acf0de`, comment only (door 5074's A-r6-1)

**`db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql`** (+4 −2, header only)
- Before:
  `-- register's entry 32; and the 0129 the hardener branch carries` / `-- (\`0129_the_hardener_names_its_catalogs.sql\`) is the known sibling.`
- After:
  `-- register's entry 32 (numbered 33 at landing, the hand's assignment of` / `-- 2026-10-13: HARDENER-1 is entry 32 on main); and the 0129 the hardener` / `-- branch carries (\`0129_the_hardener_names_its_catalogs.sql\`) is the` / `-- known sibling.`
- The SQL is unchanged: from the `BEGIN;` line (172 before, 174 after) to the end, 12,246 bytes, `cmp`-equal before and after, sha256/16 `8403fc2938137160`.

**`exchange/CHECKER_CHANGES.md`** (+20 −0)
- A dated italic line directly under the entry's opening note: numbered **33** at landing (the hand's assignment, 2026-10-13); HARDENER-1 is 32 on main. From that line on, the eight `### 32 · round N` sub-headings and the two in-text "entry 32" mentions read as 33.
- The round-7 note quotes both round-6 verdicts with their paths: 5074 `:5` and `:128`; 5075 `:5`, `:114`, and its ruling-123 line at `:130`.
- A-r6-2 is not cured (you carry it as an advisory); A-r6-3 and A-r6-4 are not mine.

## Part 2 — the landing package, `<S>/5021/land/`

| File | sha256 | What it is |
|---|---|---|
| `land-msg-ac10.txt` | `64c9a8d1c13469e55f3be37e8887ddfc8dd86f574aba5a326243c91f6202b577` | The message, with three placeholders: `__BASE_SHA__` (in "This landing's base is main at __BASE_SHA__."), `__DOOR_R7_A__`, `__DOOR_R7_B__` |
| `banner-ac10.txt` | `553279283f52e338d476d26c85935b9a5bc35e1d8663dcf8d778e96838c1feca` | One line, with placeholders `__BANNER_DOOR__`, `__DOOR_R7_A__`, `__DOOR_R7_B__`; the window wraps it to 57 lines |
| `log-entry-landing-ac10.txt` | `93ce4dee52dfbc9074b249a10c0f52ae1f5a2f833cc0e92d804f4e029986c420` | Six lines, RULINGS-1's shape; no placeholder, no "@" |
| `free-tree-window-ac10.sh` | `8a8a83f623f4624f527288c2027d2ea13cfcb4dec216648b823bebd7eebbff0b` | The window |
| `SUMS-ac10.txt` | — | The SUMS list (below) |
| `wrapcheck_5021.py` | — | A helper only |

The rest of the directory is the stand-ins and the dry-run outputs:
- `remote.git`, `probe`, `probe-r328`;
- `dryrun/`: the filled messages, both dry-run outputs, the real-run output, the inserted diffs and the staged numstat;
- `merge-output.txt`, the last run's `git merge` output.

**The message**
- Subject: `land: an ambiguous send reconciles or resends once, and a worker killed at any of the five kill points is recovered by the beat — AC-10 (rulings 242 131 259; 64 89 123 235)`.
- The unit in its own words, with the floor at `MERGED_FLOORS_PROPOSAL.md:62`.
- The net diff: 36 commits, 19 files, +2817 −43, per file.
- The resolution rule.
- The product and its named ceilings.
- The instrument moves; it records that the anchor is 110, where main's HARDENER-1 entry expected 108.
- The doors round by round. Round 1's (5074) and round 2's (5075) refusal headings are copied verbatim from their reports.
- The advisories, taken or left; the runs before the gate; the revert.
- The final paragraph is `Landing-Basis: founder 2026-10-13 · …`, then `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`, then `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`, with no blank line between them.
- `evals/check_landing.py --message` on the filled copy: exit 0, and it printed the parsed basis.
- `pii.non_fictional_pii`: banner `[]`, entry `[]`, message `['email']`. The message's hit is the trailer's address; the message is not in the tree.

**Every ruling the basis cites, with its line** (the window checks each line's opening at the base):

| Ruling | File:line |
|---|---|
| 259, class 7 (the number 0130, PS-104, PS-105) | `exchange/RULINGS_2026-10-13.md:7` (on main once #328 lands; pinned at sha256 `475970897b525c61…`) |
| 242 | `exchange/RULINGS_2026-10-11.md:33` |
| 200 | `exchange/RULINGS_2026-09-30.md:468` |
| 71 | `exchange/RULINGS_2026-09-24.md:390` |
| 131 | `exchange/RULINGS_2026-09-30.md:69` |
| 147 | `exchange/RULINGS_2026-09-30.md:174` |
| 72 | `exchange/RULINGS_2026-09-24.md:425` |
| 64 | `exchange/RULINGS_2026-09-24.md:78` |
| 89 | `exchange/RULINGS_2026-09-24.md:989` |
| 123 | `exchange/RULINGS_2026-09-30.md:15` |
| 235 | `exchange/RULINGS_2026-10-11.md:5` |
| 13 | `exchange/RULINGS_2026-09-12.md:262` |
| rule 36 | `exchange/STANDING_AUTHORITY.md:143` |

**The banner's facts**
- The unit in its own words, the product, and the schema's walls with its named ceilings.
- The floor table: 1,000 rows, 5 kill points × 2 channels × 100, SEED 20261011. Outcomes 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked, 0 FAILED. These are the numbers from my runs and the doors' runs of rounds 5 and 6.
- What the code says it does not do: the sealed 12×250 matrix is "SEALED — PENDING"; the notice-level rail is not walked; one lookup per row per beat with no cap or timeout; `accepted_at` is stamped at the reconcile; a `refused_other` row never closes.
- Migration 0130, entry 33, anchor 110 measured.
- The doors by path and verdict: round 6's two reports, the round-7 placeholders and the banner door's.
- The landing as a merged state.
- "The eight steps' exclusions as the code names them": I read this as the unit's own named exclusions, the ones listed above. If you meant the loop's eight steps, the banner needs that sentence added.
- Wrap: every line is ≤ 78 characters, and no line opens with a number, list marker, heading or quote. The window enforces this after filling the placeholders.

**The window, `free-tree-window-ac10.sh`**
- Inputs: `EXPECT_BASE`, `LANDMSG`, `BANNER_DOOR`, `DOOR_R7_A`, `DOOR_R7_B`, and `ANCHOR` (default 110). Each report must exist in H and end SAFE.
- Pinned: the banner, the entry and the resolver. The message must match its pin once the three fills are mapped back to their placeholders.
- Refusals, in order:
  - the clone is on `main` and its HEAD is `EXPECT_BASE`;
  - `git ls-remote origin refs/heads/main` is `EXPECT_BASE`;
  - the porcelain is empty and no merge is in progress;
  - `gh pr list --repo librationhq/platform --state open` is empty;
  - the tip `436acf0de…` resolves by `git rev-parse` (and any branch ref equals it);
  - `a2eed0dfb` is an ancestor of main and the tip is not;
  - main's last migration is 0129 and there is no entry `## 33` on main;
  - `RULINGS_2026-10-13.md` is on main at its pinned sha, and each cited line opens as cited;
  - `fix_plan.md` and the log are untouched.
- **The merge and resolve step:**
  1. `git merge --no-ff --no-commit <tip>` must exit 1, conflicting in exactly the three files, with hunk counts 1/1/4.
  2. `python3 -I <S>/5021/r6/resolve_5021.py` resolves them (described below).
  3. `python3 tools/archmap.py` regenerates the map; `git add` the three; `archmap --check`.
  4. `git merge --quit`, so the index stays and the gate's commit is one non-merge commit on main.
- **The verification after the merge:**
  - every branch-side file outside the three equals the tip's blob on disk and in the index (`git diff --quiet <tip> -- <path>`, and the same with `--cached`), each one printed;
  - the staged set equals the branch-side files;
  - the working tree equals the index, and no conflict marker is left;
  - HEAD's register is a byte-prefix of the merged one, and the tail is the branch's entry byte for byte;
  - `test_migrations.py` holds exactly one ALWAYS assertion, its value equals `ANCHOR`, and both equal the count measured with the tree's own `sqltext.strip_comments`;
  - the migrations are contiguous, ending at 0130;
  - `ALLOWED_WEAKENINGS` parses with no duplicate key, holding 0129 and 0130 once each.
- Then the banner is inserted under the Now anchor, insertion-only, and the entry appended, append-only, as RULINGS-1's window does.
- With `DRY_RUN=1`, the merge and its checks run in a temporary `--shared` clone, which is then deleted, and nothing is written in the clone.
- One correction made during the dry runs: my first register check expected an extra blank line. Measured on the round-6 probe, the merged tail equals the branch's entry exactly, because that entry opens with its own blank line. I fixed the check to match.

**The resolver, `resolve_5021.py`** (sha256 `c724820323e21b4fbd0402a377111f13ae09b96a43e3375411d498e37f326ae1`). It replaces each conflict hunk by one rule: both sides kept whole, main's first. Per file:
- **Register:** main's block, a blank line, then the unit's block.
- **Map:** main's rows, then the unit's rows and the unit's Total row.
- **`test_migrations.py`:**
  - hunks 1 and 2: main's lines, then the unit's;
  - hunk 3: main's, a blank line, then the unit's;
  - hunk 4: main's comment lines over the unit's comments and its single assertion. Main's `107` assertion is dropped and printed.
- It asserts no marker is left, and prints each hunk's line counts.

## The dry runs, pasted

**(a) The literal stand-in**
- `<S>/5021/land/probe` is cloned from the local bare `remote.git`, with main at `659efeedd`. Exit 1:
  `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`
- This refusal is correct: AC-10 cannot cite ruling 259 before #328 lands. The `gh pr list` check before it passed, with 0 PRs open at 19:32 IST.

**(b) A stand-in of main after #328**
- I added one synthetic local commit, `0c39ea2ea`, adding the 2026-10-13 rulings file onto `659efeedd`. It was made with plumbing in my scratch bare repository and never pushed.
- Inputs: `EXPECT_BASE=0c39ea2ea`. The report paths are stand-ins that end SAFE: BANNER_DOOR = `floors/DOOR-AC10-a-r4-5074.md`; DOOR_R7_A/B = the two round-5 reports.
- Output, exit 0:
```
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 243 lines -> 278 lines
  map Total: main's | **Total** | **65** | **92** | **233** | **64** | **52** | | unit's kept: | **Total** | **65** | **95** | **234** | **64** | **52** |
ARCHITECTURE_MAP.md hunk 1: ours 2 lines, theirs 2 lines -> 3 lines
packages/spine/tests/test_migrations.py hunk 1: ours 18 lines, theirs 79 lines -> 97 lines
packages/spine/tests/test_migrations.py hunk 2: ours 4 lines, theirs 12 lines -> 16 lines
packages/spine/tests/test_migrations.py hunk 3: ours 6 lines, theirs 22 lines -> 29 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
packages/spine/tests/test_migrations.py hunk 4: ours 5 lines, theirs 12 lines -> 14 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: db/apply_harness.py
  = tip's blob: db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql
  = tip's blob: design/console/DESIGN.md
  = tip's blob: exchange/PROVISIONAL_SETTINGS.md
  = tip's blob: packages/spine/notify/restore_reach.py
  = tip's blob: packages/spine/notify/send.py
  = tip's blob: packages/spine/tests/delivery_receipt_model.py
  = tip's blob: packages/spine/tests/test_ac10_crash_replay.py
  = tip's blob: packages/spine/tests/test_delivery_receipt_matrix.py
  = tip's blob: packages/spine/tests/test_journey_3_recipient_guided.py
  = tip's blob: packages/spine/tests/test_journey_4_maintainer_recovers.py
  = tip's blob: packages/spine/tests/test_send_worker.py
  = tip's blob: packages/spine/tests/test_workorder.py
  = tip's blob: packages/spine/worker.py
  = tip's blob: tools/stranger_sources.json
  = tip's blob: web/src/console/lexicon.ts
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (244 lines, 57594 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — measured 110 over 130 migrations (0001–0130)
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  staged: 19 branch-side paths; the working tree equals the index
DRY RUN — nothing written. Would insert 57 banner lines + 1 blank (+58 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-13 · A KILLED SEND IS RECOVERED BY THE BEAT, AND AN AMBIGUOUS
  last:  > activation, no real wire.
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a kille
DRY RUN — every refusal passed and the merge checks held in a temporary clone (deleted); <clone> was not written
```

**(c) The real run into a throwaway `--shared` copy of (b)**, exit 0, then discarded:
```
banner inserted directly under the Now anchor (57 lines, longest 78); the entry appended to the log
=== read-back ===
  fix_plan: +58 -0   log: +6 -0   (removed must be 0)
  residue: 21 lines (the staged branch-side files + fix_plan + log), as expected
READY — gate: …
```
- The inserted bytes are kept in `dryrun/inserted-fix_plan.diff` and `dryrun/inserted-log.diff`, and the staged numstat in `dryrun/staged-numstat.txt`.
- Both stand-in clones are clean (porcelain 0).

## SUMS (`SUMS-ac10.txt`): sha256 of each branch-side file at the tip, read with `git show`

| File | sha256 |
|---|---|
| `ARCHITECTURE_MAP.md` | `0be03c82e2db871f9019f34b51fd82c3e8cbd3b52d41df02659d946fc753b2f5` |
| `db/apply_harness.py` | `21e3fcc6d1ea8ab598a1633f3bc371e0c2d5059a60b7659dde708154f7815abd` |
| `db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql` | `35f62af027ed6fb37e413029d445de1287e305cad9970be57095b100fa39392a` |
| `design/console/DESIGN.md` | `f92774a9125b2f2a557a1186acd8b20c2b3d01b066ba47b0a8e9c5693dfba4bc` |
| `exchange/CHECKER_CHANGES.md` | `f82b1073f54881f3d5f2de105fa2cc99e4e45937f67d7bc4d41cf5a729d0f108` |
| `exchange/PROVISIONAL_SETTINGS.md` | `2f83c718567674a917c5992a379f3ae9a4ee451668a1f160ded470c0ea8d001b` |
| `packages/spine/notify/restore_reach.py` | `463da71ef4d664ebcd13c72f22523cdd7d06a9c0966e16d48a8760354dc4c358` |
| `packages/spine/notify/send.py` | `dd104c8d80cdb0cf259b1ccef72fe015cef0185178c4f7b835a6b52d9ca50ed6` |
| `packages/spine/tests/delivery_receipt_model.py` | `285710dfd0ac699dae722e0c479883c08ca3c6c494dbbafc5f85faaa5de35915` |
| `packages/spine/tests/test_ac10_crash_replay.py` | `e1992492d5bb4df6e12e56eb28a823dfd4b092debcaa1e48b0c079953cff1fda` |
| `packages/spine/tests/test_delivery_receipt_matrix.py` | `be2adbb875f6581e16d739f328f840e18cc8e455aa98e18abc334eee30806821` |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | `0d02dd2609c9acc9185d8ba4a409ddfad44846664c9211720cb0ed474924f1ef` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | `58cf8c9fb3ed6ea293161a7bf85cb199cf452416bb2bd23a03fc26172c6f95d4` |
| `packages/spine/tests/test_migrations.py` | `29932b26e402c53a0c2eb40ce5cd282d3bf377d12b9bbe68ae8be60d24c86303` |
| `packages/spine/tests/test_send_worker.py` | `0a9983b41aa13bf45dde6093fabc6b0f4cd42bc77b22a23430d6aba137305d53` |
| `packages/spine/tests/test_workorder.py` | `c14af304daf9de1f0b5fe2dd008570d93f4ee31f0a38830f23ae08d332f81ba3` |
| `packages/spine/worker.py` | `095bd17a47bd7e4a6fcea8d1b7dddadff9247f436622645c387c8cd17a9e1a17` |
| `tools/stranger_sources.json` | `e42cce04115b2f200ee0d638f1238038c3780b84a79553de83798f331f7dccfd` |
| `web/src/console/lexicon.ts` | `5fd22f83a974346e62758c94184b48cacf6f0a45e14574f2fce624c7ced73cd4` |

The message, banner, entry and window shas are in the package table above; the resolver's is in its own section.

## Not done, or done differently — for you to decide
- **The basis date.** No 2026-10-13 ruling names AC-10. The one ruling of that date the basis cites is 259 class 7, and it covers only the number 0130 and the two provisional settings. The unit's mandate is ruling 242 (2026-10-11) and ruling 200. If you hold no word of his dated 2026-10-13 for this landing, the honest choices are `founder 2026-10-11 · ruling 242 …` or `unattended · ruling 19`, as HARDENER-1 used. You review the basis before use.
- **Rule 38** (`STANDING_AUTHORITY.md:158`): "A landing may not rest on a report that is not retrievable at that commit". This landing rests on door reports and on `exchange/FLOOR-ENUMERATIONS.md`, none of which is on main. The texts say so ("a file not on main"). HARDENER-1 carried its records under `evidence/`; this package does not. If you carry them, the window's expected residue must grow.
- **The stand-in commit `0c39ea2ea`** simulates #328 so the full dry run could pass. The literal `659efeedd` stand-in refuses on rule 36, as it should.
- **The GitHub-origin URL refusal from R-1's window is not carried.** The brief's refusal list omits it, and the stand-in's origin is local. I can add it.
- **`git merge --quit` after staging** means the gate makes one non-merge commit rather than a commit with MERGE_HEAD in progress.
- **The round-7 door paths** are inputs and placeholders, as you will give them.
- The SQL comment cite prefixes lost their trailing spaces in the window file. Prefix matching is unaffected.

**Doors owed:** 5074 and 5075, round 7, on the delta `77b93485c..436acf0de` and on this package.

**Revert, newest first:**
`git revert 436acf0de 77b93485c 40447c6ec b999170f4 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

436acf0de088b2cdb89fe19282585a3f3b969813
