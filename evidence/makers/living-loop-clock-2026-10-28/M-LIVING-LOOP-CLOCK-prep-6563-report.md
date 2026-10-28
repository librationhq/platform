*Saved verbatim from the report of maker 6563 on living-loop-clock; nothing below this line is added or removed.*

#6563 — MAKER, landing prep of living-loop-clock: one manifest commit, branch `claude/living-loop-clock-prep-6563`, head `55ae912933b54feaef065e4d152a8403ed26aef3`

Worker 6563 (Opus 5.5, xhigh), stream L, under root 6319. The brief's sha256 matched the value I was given before I read it. Clock: my first command wrote STARTED `2026-10-27T13:45:08.960292+00:00`, so the mandatory stop is 15:15:09Z and the hard stop 15:25:09Z. Every time below is from `date -u` or a script's UTC clock.

Notation: paths such as `saves/…`, `evidence/…`, `scripts/…` and `msgs/…` are relative to this report's own folder. H is the hand's checkout, E is root's ceremony folder, `<T>` is my worktree, and `<S>` is my scratch folder. Another worker's report is named by its worker number.

## Status first

**COMPLETE**, with witness 3 as measured in its section. One commit on a new branch off the doored head; nothing pushed to origin; nothing landed.

- Branch `claude/living-loop-clock-prep-6563`, created from `c11bdb84597cb1914cc7d6dc3c8257afc1ff7491` by the brief's `worktree add` command (`HEAD is now at c11bdb845 tools: move the living loop's digest in the stranger contract`).
- Its one commit: `55ae912933b54feaef065e4d152a8403ed26aef3` (tree `8b62d3a52ae457d32ce8428940d95a5b867b7671`, parent `c11bdb84597cb1914cc7d6dc3c8257afc1ff7491`), subject `tools: the landing manifest for living-loop-clock`, committed 14:02:44Z.
- Branch sha pushed to origin: **none**. Pushed to the stand-in origin only (`<S>/origin.git`), where `ls-remote` printed `55ae912933b54feaef065e4d152a8403ed26aef3	refs/heads/claude/living-loop-clock-prep-6563`.
- (b) did not apply: `archmap --check` exits 0 at the head, so the map is not regenerated.

## Files changed (the whole commit)

| path | numstat | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `tools/landing/manifests/living-loop-clock.toml` (added) | `165 0` | 165 | 8,422 | `1770812f39a68e44` | `49cc32f8073a743f8b0036259553c69d87220ece` |

No other path changes (witness 1).

## For root, first

1. **Two of the five reports are held under E2-P, and one of them is ruling 123's condition-2 answer.** The bypass door's report (6521) writes two working-folder locations with a leading tilde (saved lines 5 and 92), and the precheck's (6518) three (saved lines 49, 103 and 134). The tilde form is an absolute path into the account's home that is not ruling 287's home token, so I read both as private references under E2-P. Consequence: the second door's written answer, which the register entry names as condition 2's evidence, stays in REC and is listed under Not carried; it does not reach main in the records part. Holding is the conservative reading and is reversible: moving either to the lane is a manifest-only change (both screen NEW 0 and pass the guard).
2. **Three carried reports hold raw home paths that the engine redacts to the home token** (6510: 1 substitution, 6515: 2, 6520: 2). After redaction they are home-token paths into the worktrees folder and, for 6520, into the reviews folder. E2-P says the token form is carried, so I carried them. If root reads E2-P's list of working folders as holding even token-form paths, these three move to `not_carried` (a manifest-only change).
3. **The signing door's file name** follows `[records].door_tag = "LIVING-LOOP-CLOCK"`: `DOOR-LIVING-LOOP-CLOCK-banner[-rN]-NNNN.md`. The one glob `exchange/session-2026-10-11-claude/*-LIVING-LOOP-CLOCK-*` matches every save, the final maker's and that door's. REC holds no file the glob matches today, so root's copies of the five saves plus the final maker's save make up the whole set.
4. **`[basis].co_author = "Claude Fable 5.1"` and `[basis].session` = the session link in my trailers.** Both describe the landing commit root writes; I copied the engine manifest's co-author form. Root confirms them.
5. **Real main has not moved:** `git -C H ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` at 14:42:43Z, and the same read printed no `claude/living-loop-clock-prep-6563` on origin. A gate oracle (`evals/run_evals.py` and `evals/statespec_shards.py`) ran from about 13:56Z; witness 3 waited for it, as the test rule says, and ran only after the count read 0. Root's coordinator told me at about 14:42Z that root's real engine gate is now running its full oracle; I ran nothing after that message but DB-free screens.

## The manifest, field by field, with each source

| field | value (described or quoted when short) | source |
|---|---|---|
| `[unit].id` | `LIVING-LOOP-CLOCK` | the brief |
| `[unit].title` | the living loop's quiet beat is held at every campus minute | C1's subject, in my words, lower case (field rule) |
| `[unit].branch` | `claude/living-loop-clock-prep-6563` | the brief: the tip is this branch's head |
| `[unit].tip` | `self` | the brief; `manifest.py` admits it with `--tip` |
| `[unit].base` | `7d9185acef112b0da5b3123350f9de6e9428066c` | `git merge-base` of the stand-in main and the head, and of real main and the head; the engine's `checks.base` accepted it in both pairs |
| `[unit].rulings` | `123 64 235 286` | the four rulings the unit's register entry heading and 6515's citations name; each has a `[[basis.cites]]` row (rule 36) |
| `[deps]` | empty | ruling 282: the unit depends only on the register's state |
| `[merge]` | `mechanics = "merge"`; one `[[merge.file]]` row, `exchange/CHECKER_CHANGES.md`, `register-append`, `hunks = 1` | measured: `merge-tree` of the stand-in main and the head conflicts in exactly the register (`conflicted ['exchange/CHECKER_CHANGES.md']`); the dry accepted the row |
| `[basis]` | founder, `2026-09-30`, ruling 123, cite `exchange/RULINGS_2026-09-30.md:15`; a statement in my own words; session and co-author as above | ruling 123 is the authority for moving a bound file's digest, the change that makes this a checker change; the date is its rulings file's (`checks.cites` requires it) |
| `[[basis.cites]]` | 123 at `RULINGS_2026-09-30.md:15` (`## 123 · `); 64 at `RULINGS_2026-09-24.md:78` (`## 64 · `); 235 at `RULINGS_2026-10-11.md:5` (`**Ruling 235 — `); 286 at `RULINGS_2026-10-14.md:31` (`**286 — `) | each line read on main for its heading marker only; `check` passed rule 36 |
| `[records].door_tag`, `globs` | `LIVING-LOOP-CLOCK`; `exchange/session-2026-10-11-claude/*-LIVING-LOOP-CLOCK-*` | dash-bounded, as root's 22:01Z decision (4) asks |
| `[records].final_maker` | `exchange/session-2026-10-11-claude/M-LIVING-LOOP-CLOCK-prep-6563-report.md`, `sha256 = "at-dry"` | the brief, exactly |
| `[records].lane` | 6510, 6515, 6520, each with its save's sha256; 6520 also pins `last = "SAFE"` | the E2 and E2-P screen (next section) |
| `[records].not_carried` | 6518 and 6521, each with its own reason | the same screen |
| `[substance]` | what it is; what it does not do; what does not change; the checker moves (required, since ruling 64 is cited); the merge note; the revert scope | my own words, checked against 6510's and 6515's measurements, the doors' readings and the stand-in dry; no ruling quoted |
| `[[decisions]]` | ten rows: 6520 A1-A7, 6518 A1-A4 and 6521 A1-A3, each with a disposition | each door's Advisory section; the dispositions are in the next-but-one section |

## The saves, the screen and the placement

Each save is under `saves/`: line 1 is the header *Saved verbatim from the report of <role> <N> on living-loop-clock; nothing below this line is added or removed.*, then one empty line, then that worker's FINAL.md unchanged. `tail -n +3 <save> | cmp - <that worker's FINAL.md>` printed `cmp ok` for all five, and `scripts/w5_6563.py` re-checked it (`tail-3 equals … True`).

Instrument (named, as E2-P asks): `scripts/e2_6563.py`. For each save it runs `carry.report` and `carry.carried_bytes` at the engine's code from `ee8940cd3`, then 6509's `r241_6509.py --textfile` on the carried bytes (the 09:19Z file-mode screen, sha256 `afeb9cab67ed7a90…`), then its E2-P class: a line holding a raw home path, a tilde-prefixed path, a path under the system's private or temporary directories (where the session scratchpad lives), or an iCloud path. A home-token path is counted apart, as E2-P carries it. Then `carry.guard` against the stand-in clone.

| save | bytes | sha256 | carry.report kind, agent, round | redactions | NEW | PRIOR | E2-P lines | home-token path lines | guard | placed |
|---|---|---|---|---|---|---|---|---|---|---|
| `M-LIVING-LOOP-CLOCK-6510-report.md` | 38,782 | `c6847cae92128cfaff2bbd0643e3f91cac9d66200ac84969d257dbf5e3f5d098` | maker, 6510, first | 1 | 0 | 21 | 0 | 1 | passes | lane |
| `M-LIVING-LOOP-CLOCK-r2-6515-report.md` | 35,988 | `57145c6c46b4e49a447f7b4c341321d98291888c868e8da8c02b0eeab6ea9232` | maker, 6515, 2 | 2 | 0 | 19 | 0 | 2 | passes | lane |
| `DOOR-LIVING-LOOP-CLOCK-ordinary-r2-6520.md` | 50,004 | `d5b91d184c6d5975ee3fb99a9c3c2154b072728315d9311420627978c0680b0f` | door, 6520, 2 | 2 | 0 | 16 | 0 | 1 | passes | lane |
| `DOOR-LIVING-LOOP-CLOCK-precheck-r2-6518.md` | 49,245 | `fc30bc56a16e305c8223cd54177a0eabbb4d7cd119e27feff3f86e83bae9023e` | door, 6518, 2 | 2 | 0 | 20 | 3 | 2 | passes | not_carried |
| `DOOR-LIVING-LOOP-CLOCK-bypass-r2-6521.md` | 35,514 | `2b28da715d59d99ee1f049d513dbe9172c4e4dd56ea5a4f075ff84ab5863ca1e` | door, 6521, 2 | 0 | 0 | 17 | 2 | 0 | passes | not_carried |

The instrument's result line for each, verbatim (from `<S>/e2.txt`): 6521 `FAILING HITS: 17 | by class: {'PRIOR': 17} | T1 0 T2 17 | messages 0`; 6520 `FAILING HITS: 16 | by class: {'PRIOR': 16} | T1 0 T2 16 | messages 0`; 6518 `FAILING HITS: 20 | by class: {'PRIOR': 20} | T1 0 T2 20 | messages 0`; 6510 `FAILING HITS: 21 | by class: {'PRIOR': 21} | T1 0 T2 21 | messages 0`; 6515 `FAILING HITS: 19 | by class: {'PRIOR': 19} | T1 0 T2 19 | messages 0`.

Names: makers as `M-<id>-[rN-]<N>-report.md` and doors as `DOOR-<tag>-<kind>-r2-<N>.md`, following the engine manifest's form (its round-10 doors carry `-r10-`). `carry.door_of` reads each as intended (the table's third column). Round 2 is the unit's round that the precheck and both doors judged; round 1 carries no `-rN`.

One more count, disclosed and not a hold: 6515's save has one line naming two walled directories as `git grep` exclusions. It is not an absolute path, so E2-P does not class it.

## The decisions (each door advisory's disposition)

| door, ids | disposition, in short | why it is true |
|---|---|---|
| 6520 A1, A2 | left as worded; the suggested words wait for the next change to those lines | rule R1: this commit adds only the manifest |
| 6520 A3 | left as worded; the next unit to move the digest still owes both doors (cites ruling 123's line) | the door's own point that the rule binds whatever the entry says |
| 6520 A4 | left on the branch; branch messages never reach the landed history | the engine writes the landing message (squash) |
| 6520 A5 | answered by the later beat-clock design: one send clock per beat, read from the wall clock, with this leg among that unit's witnesses | root's beat-clock rulings of 2026-10-26T22:54Z and 2026-10-27T03:59Z and that unit's spec |
| 6520 A6, A7 | outside this unit; they stay with the hand | the unit touches neither that suite nor the quiet predicate |
| 6518 A1 | answered by the ordinary door's margin measurement | 6520 item 2 measured the margin far above that gap |
| 6518 A2, A4 | noted: no landing text quotes a merge tree id; a prior-text row refuses nothing | witness 4's texts; the 09:19Z rule |
| 6518 A3 | taken by the ordinary door's two-form screen and the engine's guard over each save | 6520's self-screen section; witness 5 |
| 6521 A1 | left as worded; the cure holds whichever cause the comment names | the door's own A1 |
| 6521 A2, A3 | noted: no deletion of the witness is proposed; the phantom path is the brief's | the door's own A2 and A3 |

In the rendered message, 6520's rows paste its own advisory headings (its report is carried); 6518's and 6521's rows print their ids and the engine's held clause only (E8).

## The stand-in

- `scripts/standin_6563.py <S> <S>/engine` (`<S>/engine` is `git archive ee8940cd3 tools/landing`): a bare `<S>/origin.git` borrowing H's objects (alternates, read only). Its main is ONE synthetic single-parent commit over `7d9185ace`, by 6508's simulation method reduced to the engine: `git merge-tree` of `7d9185ace` and `ee8940cd3`, the register resolved by the engine's own rule with a landing note numbered by `facts.register_number`, and the map regenerated by the merged tree's own `tools/archmap.py`. Result lines: `merge-tree 7d9185ace ee8940cd3: tree f6509f3dc1197ea7da95ce371cde9a1ed76138b9 conflicted ['ARCHITECTURE_MAP.md', 'exchange/CHECKER_CHANGES.md']`, `register: engine entry number 37; addition lines 16`, `stand-in main c4efe9d050ad48f59a95285c74995b1bfd9fb2bb tree 93795423b808793697f90b74c4316c4f9d37e9fe`.
- `<S>/clone`: a shared clone of it on main, whose origin URL is the GitHub remote rewritten by `url.<S>/origin.git.insteadOf` (the engine's dry names the rewrite, and a real run refuses it). `get-url` printed `<S>/origin.git`; clone HEAD `c4efe9d050ad48f59a95285c74995b1bfd9fb2bb`, porcelain `0`.
- The synthetic squash leaves out what the real engine landing also writes: its fix_plan banner, its log entry and its code-lane evidence files. This unit's branch touches none of those paths, so they do not change this manifest's `[[merge.file]]` rows on my reading, but root's real dry re-measures them (next section but one).
- Trial commits before the real one were written only into the stand-in's own object store (`scripts/trial_6563.sh`; three trials, each `CHECK` then `PACKAGE`). Two of them showed NEW windows in the rendered texts (my basis statement and one reason) and one in a manifest comment; I re-worded each in my own words before committing. None of those objects is in H's store.

## Witnesses, each with its verbatim result line

**1.** `git -C <T> diff --name-only c11bdb845 HEAD` → `tools/landing/manifests/living-loop-clock.toml` (one line). `git diff --numstat` → `165	0	tools/landing/manifests/living-loop-clock.toml`. `python3 -I -B <T>/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. `status --porcelain` → 0 lines.

**2.** `scripts/w2_6563.sh 55ae912933b54feaef065e4d152a8403ed26aef3`, the engine's code from `ee8940cd3` on PYTHONPATH (`python3 -P -B -m tools.landing …`), `--manifest` a copy of the head's committed manifest, `--hand <S>/hand` (the five saves plus a provisional final maker's save of 237 bytes), `--tip 55ae912…`. Captures, masked: `evidence/w2-*.txt`.
- Stand-in, check (exit 0): `CHECK: every pre-merge refusal passed for LIVING-LOOP-CLOCK on main at c4efe9d05; register entry 38 is next; nothing written`. The register entry it names: **38**.
- Stand-in, dry (exit 0): `DRY RUN — nothing written in <clone>. Would insert 61 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1687. The code PR: its diff, measured as the CI door measures it, is 35,754 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 3 reports in 1 part(s).` then `PACKAGE 2ca2ad8a492d66a1 — the texts are in <S>/w2-standin-out; the signing door's report must quote this line.` DRY-STAMP: base `c4efe9d05…`, tip `55ae912…`, manifest digest `904469d934de5290…`, 8 texts.
- A second stand-in dry, with a draft of this report in decision H's saved form in place of the provisional file (`<S>/hand-check`), exit 0: `… The code PR: its diff, measured as the CI door measures it, is 57,489 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 3 reports in 1 part(s).` then `PACKAGE 19a148ac9d392b6f — …`; its eight texts: `TOTAL files 8 NEW 0 private-reference lines 0`. The draft is not this file's final bytes, so root's dry re-measures both.
- Real main unchanged (a second stand-in whose main is `7d9185ace` exactly), check (exit 0): `CHECK: every pre-merge refusal passed for LIVING-LOOP-CLOCK on main at 7d9185ace; register entry 37 is next; nothing written`.
- Real main, dry (exit 1): `REFUSE: the conflicted set is [], not the manifest's ['exchange/CHECKER_CHANGES.md'] (with [] admitted clean)`. This refusal is due only to the engine not being on main: without the engine's register entry, the unit's append merges clean, so the register row this manifest needs after the engine lands has no conflict to resolve.

**3.** `scripts/merged_6563.py` built the merged tree as the engine's dry builds it for this manifest: `merge-tree c4efe9d05 55ae91293: conflicted ['exchange/CHECKER_CHANGES.md']`, `register entry 38; merged commit 2e2ebf4ec31fbf90b818ddac3ec15cf315655184 tree ae06fe0fcab3a52f435eac0b2c602b7622bf3255`, checked out at `<S>/merged` (porcelain 0; its `tools/landing/manifests/` holds `landing-engine.toml`, `living-loop-clock.toml` and `staging-1.toml`). Its own `archmap --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. Then `scripts/w3_6563.sh`, run with `nohup`, one test process at a time, each after the brief's oracle count. The oracle count read 2 (a gate oracle, `evals/run_evals.py` and `evals/statespec_shards.py`) from 14:05:34Z, so every step waited; it read 0 at 14:23:18Z. Log `evidence/w3-log.txt`; each run's capture beside it, masked:
- `packages.spine.tests.test_landing_engine` on the merged tree, macOS (`Python 3.14.3`), 14:23:18Z-14:24:47Z: `Ran 94 tests in 88.658s` / `OK`, exit 0, 0 skip lines.
- The same in the Linux image `spine-linux-5154` (`u2404-py31215`, my container `spine-scratch-pg-6563`, `--rm`, the tree mounted read-only), 14:24:47Z-14:28:54Z: `Python 3.12.15` / `Ran 94 tests in 245.556s` / `OK`, exit 0, 0 skip lines.
- `packages.spine.tests.test_living_loop` on the merged tree, macOS `3.14.3`, `SPINE_TEST_WORKER=6563`, cwd the merged tree, 14:28:54Z-14:29:36Z: `Ran 21 tests in 41.266s` / `OK`, exit 0, 0 skip lines. No run spans 06:59Z.
- Afterwards the runner removed `spine-intake-test-pg-6563` and logged `after: porcelain-lines 0 my-containers 0`; at 14:42Z `docker ps -a` names no container of mine.
The engine's tests load every real manifest of the tree, this one included, so the merged tree's 94 green on both interpreters covers it. I ran no other module, and no full oracle.

**4.** `scripts/texts_6563.py` over the eight rendered texts of the head's stand-in dry (copies in `evidence/dry-texts-standin/`; screen in `evidence/w4-texts-screen.txt`): `banner-wrapped.txt: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | private-reference lines 0 []`; `banner.txt: FAILING HITS: 6 | by class: {'PRIOR': 6} | …`; `land-msg.txt: FAILING HITS: 14 | by class: {'PRIOR': 14} | …`; `log-entry.txt: FAILING HITS: 5 | by class: {'PRIOR': 5} | …`; `README-doors.md: FAILING HITS: 5 | …`; `README-makers.md: FAILING HITS: 5 | …`; `README-records-1-doors.md: FAILING HITS: 4 | …`; `README-records-1-makers.md: FAILING HITS: 4 | …`; each with `private-reference lines 0`. Total line: `TOTAL files 8 NEW 0 private-reference lines 0`. The same instrument over the committed manifest file: `living-loop-clock.toml: FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0 | private-reference lines 0 []`.

**5.** `scripts/w5_6563.py` (`evidence/w5-saves.txt`), reading the rows from the head's committed manifest, each guarded at the engine's code against the stand-in clone and against the merged tree:
- `lane M-LIVING-LOOP-CLOCK-6510-report.md: bytes 38782 sha256 c6847cae… | pin equal True | tail-3 equals …/FINAL.md True | guard@stand-in passes; guard@merged passes`
- `lane M-LIVING-LOOP-CLOCK-r2-6515-report.md: bytes 35988 sha256 57145c6c… | pin equal True | … True | guard@stand-in passes; guard@merged passes`
- `lane DOOR-LIVING-LOOP-CLOCK-ordinary-r2-6520.md: bytes 50004 sha256 d5b91d18… | pin equal True | … True | guard@stand-in passes; guard@merged passes`
- the two held saves also pass the guard at both trees; they carry no pin by design.
- the final maker's save, `saves/M-LIVING-LOOP-CLOCK-prep-6563-report.md`, is written only after this file is final, so its sha256 and its guard result stand in COMPLETION.json, not here (a file cannot carry the digest of bytes that contain it). A draft of this report in the same saved form passed the guard at both trees: `kind, agent, round: maker 6563 None | redactions 0`, `clone guard passes`, `merged guard passes`.

**6.** This report is written for the code lane. It names no home path, no absolute path into the reviews folder, the worktrees folder, root's ceremony folder or the session scratchpad, and no account name; scratch and tree paths are written `<S>`, `<T>`, H and E. The screen and the saved form's guard are in the last section and in COMPLETION.json.

**7.** The message (`msgs/c1.txt`, 23 lines, longest 71) is my own words and quotes no ruling; it ends with the two trailers exactly. File mode: `c1.txt: FAILING HITS: 2 | by class: {'PRIOR': 2} | T1 0 T2 2 | messages 0 | private-reference lines 0 []`. Range mode over the commit (`r241_6509.py H 55ae912… --frm c11bdb845`, `evidence/r241-range-prep.txt`): `FAILING HITS: 11 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 9} | T1 2 T2 9 | messages 1`, with 0 rows classed NEW. The committed body equals `msgs/c1.txt` (`cmp` printed `committed body equals c1.txt`).

## What the real landing must re-measure

Every generated value of the stand-in dry rests on a synthetic engine squash and a provisional final maker, so root's real check and dry after the engine merges re-measure at least:
- the `[[merge.file]]` rows: on the stand-in the conflicted set is exactly the register; the real engine landing also writes its fix_plan banner, its log entry and its evidence directories, none of which this branch touches, so I expect the same one row, but this is not established until the real dry;
- the merge note's claim that the register is the only file both sides change: true over the synthetic squash; it becomes false if any other unit lands between the engine and this unit;
- the register entry number (38 here) and the landing names the number sentence lists (here the engine's is named by the stand-in commit's short sha; on main it is named by the real landing's subject);
- the log line the entry follows (1687 here, without the engine's own entry) and the fix_plan banner's line (19 here);
- the base sha, the code PR's byte count (35,754 here, with a 237-byte provisional final maker; the real save of this report is larger), the final maker's pinned sha256, the PACKAGE id, and the evidence directory's date (the local date);
- the eight texts' screen with the real final maker and the real signing door named.

## What I did not do, or could not establish

- I did not push to origin, run `run`, `gate` or `records`, save into REC, or write in H's working tree (the brief reserves each to root).
- **Not established:** whether the real engine landing changes any `[[merge.file]]` row; whether root reads E2-P as I did for tilde paths (held) and home-token paths (carried); the landing commit's co-author line.
- The provisional final maker in `<S>/hand` stands in for this report's save; my dry's texts therefore name a 237-byte file where root's will name this report's save.
- I read the brief's admitted sources as needed: the five unit reports whole; 6508 items 1(a)-(e); 6519 sections 3 and 8; 6551's stand-in and test scripts; 6512 sections 2-5; the decisions log entries the brief names; the engine's `manifest.py`, `checks.py`, `carry.py`, `facts.py`, the parts of `merge.py` and `texts.py` the manifest reaches, and its two model manifests. I did not read 6509's report beyond its instrument, 6551's report beyond its E2-P lines, or the precheck and doors' briefs.

## Slips, disclosed

1. I read the errors ledger's curated index after I had already built the stand-in, not before my first command chain.
2. One early command ran the stand-in builder as `cd <S> && python3 …`, a `cd` in a command chain. The script uses absolute paths, so the `cd` changed nothing; later commands carry none.
3. Two read-only commands piped into `tee`; I printed the left side's status with `${pipestatus[1]}` in one of them and not in the other (the stand-in build, whose result lines are above).
4. My run stopped on a network error between about 14:15Z and 14:42Z (the coordinator's message; I saw no error myself). The background runner kept going and finished at 14:29:36Z; on resuming I read its log and re-ran nothing.
5. My worktree, my clones and the stand-in dry's temporary clone check out main's whole tree, which includes names under walled directories (43 names in main's tree by a count of names only). I opened none of them.

## Revert

The commit is on a branch that only the stand-in holds: `git -C <T> revert 55ae912933b54feaef065e4d152a8403ed26aef3`, or drop the unit's prep entirely with `git -C H worktree remove <T>` then `git -C H branch -D claude/living-loop-clock-prep-6563`. After a landing, the landing commit's own revert.

## Self-screen of this report

Instrument: `scripts/texts_6563.py`, which runs 6509's `r241_6509.py --textfile` and counts private-reference lines (E2-P's class plus any mention of the reviews or worktrees folders or a home-token path). The pass on this file before this section was written: `FINAL.md: FAILING HITS: 11 | by class: {'PRIOR': 11} | T1 0 T2 11 | messages 0 | private-reference lines 0 []`. Earlier drafts gave NEW 0 too; I re-worded four lines whose class labels named system directory prefixes, so that no mechanical path count trips on them. The pass over the final bytes, the final file's sha256 and its saved form's guard result are recorded in COMPLETION.json and `evidence/final-screen.txt`.
