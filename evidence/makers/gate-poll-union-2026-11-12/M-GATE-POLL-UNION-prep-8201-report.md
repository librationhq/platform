*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 7 times; the original's sha256 is `e62f6894f3e6658a`, as this directory's README records.*

*Saved verbatim from the report of maker 8201 on GATE-POLL-UNION; nothing below this line is added or removed.*

#8201 — MAKER: GATE-POLL-UNION record prep at dbe2cd8d5: one manifest commit places the four reports; the owed module run on main merged with the head

Worker 8201, maker, stream L under root 6319. Abbreviations: W the campaign folder; H the hand's checkout (read only); REC H's record folder exchange/session-2026-10-11-claude/; F <HOME>/Work/libration-worktrees/gate-poll-union-prep-8201 (my clone F/clone, the merged tree F/mt, stand-ins F/origin1.git and F/origin2.git with clones F/clone1 and F/clone2, the scratch hand F/hand, engine archives F/engine-*); DOORED dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda; BASE a7da1b34d8b838444af227059b50637d62a519a5; HEAD my branch head (below); MAIN the main of the hour. Times are UTC from `date -u` unless marked IST. Every program I wrote or copied is under W/8201/scripts/ (sources and digests in W/8201/SOURCES.txt), every capture under W/8201/evidence/ and W/8201/runs/.

## Preconditions

- Started 2026-11-12T05:30:11.272347+00:00 (W/8201/STARTED, written by the brief's first command; no earlier STARTED existed).
- `date -u` → `Thu Nov 12 05:32:09 UTC 2026`; `date` → `Thu Nov 12 11:02:09 IST 2026`.
- `shasum -a 256 W/8201/BRIEF.md` → `eb13e3c31127e8d931cf7b1da1202cc8046f364a267dea8907a7c6061123b35e`, equal to the pin.
- `ls W/STREAMS/GATE-ACTIVE W/STREAMS/DRAIN W/STREAMS/NO-NEW-WORKERS` → `No such file or directory` for each of the three.
- `sysctl -n vm.loadavg` → `{ 200.45 182.37 151.76 }`.
- `/opt/homebrew/bin/python3 --version` → `Python 3.14.3`; `W/6406/venv312/bin/python --version` → `Python 3.12.14`.
- `docker ps -a --format '{{.Names}}'` written to evidence/docker-start.txt; `grep -c 8201` over it → `0`.
- `git ls-remote https://github.com/librationhq/platform.git refs/heads/main refs/heads/claude/gate-poll-union-8179 refs/heads/claude/engine-admits-codex-cure-8190 refs/heads/claude/carry-1-8081 'refs/heads/claude/banner-wrap-*'` (rc 0; evidence/lsremote-start.txt):
  - `596fa2305020e471d6cb2ee1867f866324197931	refs/heads/claude/carry-1-8081`
  - `63028066f18a3c5cdc9928788db0e6d2d9272f03	refs/heads/claude/engine-admits-codex-cure-8190`
  - `dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda	refs/heads/claude/gate-poll-union-8179`
  - `c6663adb0052e9f73a803e6d7faa188678e1d136	refs/heads/main`
  - no `claude/banner-wrap-*` branch on origin.
- `gh pr list --repo librationhq/platform --state open` → rc 0, 0 bytes (no open pull request).
- The gate-wait watcher (my copy of W/8190/scripts/gatewatch.sh, re-pointed to W/8201/gate-waits/) started under nohup before any other step; its PID file reads 28423.

## Main

- At start: c6663adb0052e9f73a803e6d7faa188678e1d136 (above). Re-measured at 05:43:36Z and 05:52:31Z: the same.
- Before the final dries: `date -u` → `Thu Nov 12 08:05:03 UTC 2026`; `git ls-remote …` → `c6663adb0052e9f73a803e6d7faa188678e1d136	refs/heads/main` (unchanged), the unit's branch dbe2cd8d5, engine-admits-codex-cure-8190 63028066f, carry-1-8081 596fa2305, no banner-wrap branch; `gh pr list --repo librationhq/platform --state open` → rc 0, nothing printed. Main did not move during my run, so MT, item 4's set and both dry pairs are all on c6663adb0.

## The clone and the stack check

- `git init -q F/clone`; `remote add origin https://github.com/librationhq/platform.git`; `config remote.origin.fetch +refs/heads/main:refs/remotes/origin/main`; `fetch -q origin +refs/heads/main:refs/remotes/origin/main` → rc 0; then `fetch -q origin +refs/heads/<b>:refs/remotes/origin/<b>` for `claude/gate-poll-union-8179`, `claude/engine-admits-codex-cure-8190`, `claude/carry-1-8081` → rc 0 each. `rev-parse refs/remotes/origin/claude/gate-poll-union-8179` → `dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda` (= DOORED); `rev-parse --is-shallow-repository` → `false`.
- `checkout -q -b claude/gate-poll-union-prep-8201 DOORED` → rc 0.
- `for-each-ref` after the cut: my branch, `refs/remotes/origin/main`, the three heads, and `refs/tags/crucible-baseline` (48218efb6…, brought by git's tag following). Later I added `refs/overlap/banner-wrap-8198` (item 6, fetched read-only from maker 8198's clone) and `refs/standin/main2` (the stand-in's main, so the scans read it from my clone). No `codex/*` ref at any time.
- STACK: `git rev-list refs/remotes/origin/main..DOORED` → `dbe2cd8d5…`, `0d5a7f44c…`; `git for-each-ref --contains` for each lists only `refs/heads/claude/gate-poll-union-prep-8201` and `refs/remotes/origin/claude/gate-poll-union-8179`. No other head holds a commit of the unit. Merge base of main and DOORED: a7da1b34d (BASE).

## The branch and its one commit

- Branch `claude/gate-poll-union-prep-8201`, HEAD **ee997c8880d999bb93380ce0078c8207d65c56df**, one parent dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda (so a fast-forward of DOORED). Not pushed (the brief forbids it).
- Subject: `gate-poll-union: the records table places the unit's four reports and names the prep's report as the final maker's`, then the two trailer lines of the brief (message file evidence/commit-msg.txt).
- The manifest's diff (`git diff -U0 DOORED HEAD`, the only hunk `@@ -54 +54,9 @@`): the `final_maker` row now names `M-GATE-POLL-UNION-prep-8201-report.md` (`sha256 = "at-dry"`); a `lane` list with one row, door 8192's save, its sha256 and `last = "REFUSED"`; a `not_carried` list with the saves of 8179, 8185 and 8191, each `why = "the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back"`. `door_tag` and `globs` unchanged. Written by scripts/records_8201.py (it replaces the lines between `[records]` and the empty line before `[substance]`, and nothing else). No `base` and no `[[merge.file]]` row was added: no `check` asked for one (item 4).
- File table (`git diff --numstat DOORED HEAD`; lines at HEAD by `git show HEAD:<f> | wc -l`; sha256 of the HEAD blob): `tools/landing/manifests/gate-poll-union.toml` +9 −1, 77 lines, sha256 `a2274ac08943f170`.
- Blob equality by program (scripts/blobeq_8201.py, evidence/blobeq.txt):
  - `diff -z --name-only DOORED HEAD: ['tools/landing/manifests/gate-poll-union.toml']`
  - `ls-tree entries DOORED 2178 HEAD 2178; entries whose mode/type/blob differ: ['tools/landing/manifests/gate-poll-union.toml']; all others equal: True`
  - `hunk -54,1 +54,9: inside [records] (DOORED 51-54, HEAD 51-62): True`
  - `RESULT PASS`
  So on that proof every path but the manifest, and every manifest line outside `[records]` (title, `[basis]`, `[substance]`, the revert line, `[unit].branch`, `base`, the merge row), is DOORED's bytes, and the check's and both doors' verdicts carry.
- The web rule does not apply: `git diff -z --name-only BASE HEAD` lists five paths, none under `web/` (exchange/CHECKER_CHANGES.md, packages/spine/tests/test_landing_engine.py, tools/landing/CATALOGUE_MAP.md, tools/landing/gate.py, tools/landing/manifests/gate-poll-union.toml), and none is an API route module. The trail rule does not apply: none of the five is in main's sealed list (tools/session.py `SEALED`, checked by door 8185 at BASE and blob-equal since: tools/session.py is not among main's changed paths since BASE) or its governed list (exchange/STANDING_AUTHORITY.md, exchange/PRESUMED_RULINGS.md, 1_Vision.md, 3_Engineering.md, exchange/RULINGS_*.md); exchange/T3_TRAIL.md is not touched.
- Revert of my commit, should root want it before any landing: `git -C F/clone revert --no-edit ee997c888` (a new commit; nothing rewritten). The unit's own revert line (the manifest's `revert`) is untouched.

## Item 1 · The saves and the lane

**The unit's history, found by search.** `grep -l -E 'GATE-POLL-UNION|gate-poll-union' W/[0-9][0-9][0-9][0-9]/BRIEF.md` lists 19 briefs; by their headings the unit's own are 8179 (maker), 8185 (precheck), 8191 (door, ordinary), 8192 (door, bypass) and 8201 (this prep). The others (7369, 7370, 7371, 7375, 7376, 7378, 7379, 7381, 8183, 8186, 8190, 8193, 8195, 8198, 8199) are briefs of other units naming this one in passing, by their headings. No GATE-POLL-UNION file stood in REC when I looked (`ls REC | grep -i poll-union` → rc 1; 1,863 files), so every save is made new.

**The saves** (scripts/mksaves_8201.py: header line, one empty line, the FINAL.md bytes; written under W/8201/saves/ through a temp file and `os.replace`; evidence/saves.txt). Header form `*Saved verbatim from the report of <maker|door> <worker> on GATE-POLL-UNION; nothing below this line is added or removed.*`; the precheck is written `door`, as REC's `DOOR-GATE-TO-CI-1-precheck-8093.md` writes its first line. Names follow `carry.door_of` (the agent from the name's `-NNNN.md`, no `-rN` on a first round).

**The lane test**, in the form of W/7358/FINAL.md §9 (scripts/lane_8201.py, after W/7358/scripts/lane_8080.py and privpath_7358.py): each save's carried form (`carry.report`, `carry.carried_bytes` from an archive of main c6663adb0's tools/landing), screened by the installed screen W/6319/tools/r241_screen.py (sha256 e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf, re-hashed equal) in `--textfile` mode read against main **c6663adb0**, main's `carry.guard` over it, and the private-path test (a home path, its tilde form, a private temporary folder) over the carried form. Lane iff the screen exits 0 with NEW 0, the guard passes and no private path. NEW rows are given by the carried form's line and length only (the carried form adds a header line the engine writes where it substitutes the home path, so its line numbers sit a few lines below the report's own). Run 05:35:59Z..05:42:19Z (evidence/lane.txt).

| save | bytes | sha256 | body == FINAL.md | screen at c6663adb0 | NEW (rows) | guard | private path | last line | placed |
|---|---|---|---|---|---|---|---|---|---|
| `M-GATE-POLL-UNION-8179-report.md` | 45760 | `0e349af5929f0fd7df190aac5ec1dba6946db3fa5bb039bfe86be370e2746acb` | True | exit 0, `{'NEW': 4, 'PRIOR': 15}` | 4 (65 len 28, 66 len 28, 67 len 28, 280 len 28) | passes | none (home 0, tilde 0, tmp 0; the engine's home substitution made 4) | COMPLETE | not_carried |
| `DOOR-GATE-POLL-UNION-precheck-8185.md` | 56534 | `54f258661c3e2c7395ce1c576231f9dba75a54ba88d75e3408f544171b5ec94d` | True | exit 0, `{'NEW': 1, 'PRIOR': 10}` | 1 (99 len 28) | passes | none (substitutions 4) | SAFE | not_carried |
| `DOOR-GATE-POLL-UNION-ordinary-8191.md` | 80091 | `24fd64c5637166d272a5b6f3749c342fbb990851e865eefd1c7e27f40186b9af` | True | exit 0, `{'NEW': 54, 'PRIOR': 25}` | 54 (from line 118 on, lengths 27-28) | passes | none | SAFE | not_carried |
| `DOOR-GATE-POLL-UNION-bypass-8192.md` | 88631 | `b26d3fadcb3772c533033d9bb2a5d44d6a3f0709be31250067cd2f98576ad880` | True | exit 0, `{'PRIOR': 69}` | 0 | passes | none | REFUSED | **lane**, `last = "REFUSED"` |

The FINAL.md digests behind them: 8179 45647 bytes `3166d947ca36d2eb…`; 8185 56422 bytes `c90f3cd5fc7a5c62…`; 8191 79979 bytes `040eafeabaacdb6c…`; 8192 88519 bytes `602284f757d7d1ae…`. The 8179 save's sha256 equals the one doors 8185, 8191 and 8192 built.

Against the earlier readings (each was a claim): 8179's NEW 6 (8185 A4, at BASE) reads 4 at c6663adb0; 8185's own NEW 4 reads 1; 8191's NEW 54 reads 54; 8192's NEW 0 reads 0. The `why` of the three held rows states the lane test's reason in the precedents' words without "at this unit's base" (I read the screen against main c6663adb0, not against BASE).

Ordered by the writers' STARTED times: 8179 2026-11-11T17:45:10Z, 8185 21:25:56Z, 8191 2026-11-12T01:46:54Z, 8192 01:46:57Z (records_8201.py asserts that order).

**Door 8192's heading in the banner.** scripts/wrap8192.py builds the retelling sentence as texts.py:608-620 at c6663adb0 does (kind, agent and round from `carry.report`; no B heading, so the opening heading cut at 240 characters at a word, then `which opens "…": REFUSED` and `texts.NO_B`) and passes it through main's `write.wrap_banner` from the archive (evidence/wrap8192.txt):
- `kind door agent 8192 round None | B headings 0 | heading length 438 | last REFUSED`
- `cut heading length 232 | cut at 240: True`
- `sentence length 404`
- `WRAP OK | lines 6 | longest 77`
The real dries confirm it: the dry's banner-wrapped.txt holds the retelling (`Door 8192, its first read, \`DOOR-GATE-POLL-UNION-bypass-8192.md\`, which opens "8192 — DOOR (bypass …"`), and both `dry` runs exit 0 (item 4).

**The final maker's row**: `M-GATE-POLL-UNION-prep-8201-report.md`, `sha256 = "at-dry"`. Each dry's PACKAGE moves with this report's final bytes: a save of a later draft has another sha256, so its dry prints another PACKAGE.

## Item 3 · The owed run on main merged with the head

**Main changed no engine test.** `git diff --quiet BASE c6663adb0 -- packages/spine/tests/test_landing_engine.py tools/landing ':!tools/landing/manifests'` → rc 0. Main's side under tools/landing is three added manifests (j3-stale-recut.toml, rulings-record-a43.toml, suite-speed.toml). The replay note does not bind.

**MT** = `git worktree add --detach F/mt c6663adb0`, then each path BASE..HEAD changed written with HEAD's blob, except the register = main's file whole + the unit's added lines whole (scripts/mt_8201.py; evidence/mt.txt):
- `MT at main c6663adb0: unit paths 5 ['exchange/CHECKER_CHANGES.md', 'packages/spine/tests/test_landing_engine.py', 'tools/landing/CATALOGUE_MAP.md', 'tools/landing/gate.py', 'tools/landing/manifests/gate-poll-union.toml']`
- `paths equal to HEAD's blob (register: main's + unit's tail): 5 of 5; paths equal to main's blob: 2191 of 2191; mismatches []`
- `register: main 3515 lines + unit tail 11 lines = MT 3526; MT == main + tail: True`
- `RESULT PASS`
- The five paths were then staged in MT's index (`git add`), so the module's `ls-files` reads (its `merged.ledger(REPO)` test) see the unit's new manifest as a landing commit would; nothing committed. `python3 -B tools/archmap.py --check` in MT (my incwd runner) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit 0`.
- One limit of the proof, stated: symlinks of main's tree are counted equal as checked out, not hashed (`ponytail`-class shortcut in a scratch script, no symlink is a unit path).

**The runs** (my copy of W/8190/scripts/queue.py: one job at a time, GATE-ACTIVE, DRAIN and a gate oracle waited out before each job and polled every 15 s during it, the load rule of root's 00:29 IST entry, `SPINE_TEST_WORKER=8201`, `PYTHONDONTWRITEBYTECODE=1`, the job interpreter's bin first on PATH so a child `python3` is the same interpreter; cwd MT; the job prints its interpreter line, then `unittest.main` on `packages.spine.tests.test_landing_engine`):

| run | start..end (UTC) | load start..end | exit | interpreter line | `Ran` line | last line |
|---|---|---|---|---|---|---|
| MT-314-test_landing_engine | 2026-11-12T06:04:45Z..2026-11-12T07:09:35Z | 357.58..308.67 | 0 | `Python 3.14.3 /opt/homebrew/opt/python@3.14/bin/python3.14` | `Ran 153 tests in 3880.136s` | `OK` |
| MT-312-test_landing_engine | 2026-11-12T07:29:36Z..2026-11-12T08:04:53Z | 247.12..301.74 | 0 | `Python 3.12.14 <HOME>/Work/libration-campaign/codex-reviews-2026-10-16/6406/venv312/bin/python` | `Ran 153 tests in 2108.420s` | `OK` |

The queue's lines, verbatim (runs/queue.log): `MT-314-test_landing_engine 2026-11-12T06:04:45Z..2026-11-12T07:09:35Z load 357.58..308.67 exit 0 | Ran 153 tests in 3880.136s | OK` and `MT-312-test_landing_engine 2026-11-12T07:29:36Z..2026-11-12T08:04:53Z load 247.12..301.74 exit 0 | Ran 153 tests in 2108.420s | OK`. Neither output holds `skipped` or `expected failure` (`grep -c` → 0 each). 153 tests on each, equal to the module's count at DOORED (149 at BASE plus the unit's four). Both green, so no red rule fired and no classing run was owed. No container of mine was created (`docker ps -a --format '{{.Names}}' | grep -c 8201` → 0 at 08:05Z); the queue's `docker rm -f -v` of my two names after each job found none.

**The lesson of 2026-11-12 (pinned verdicts another unit could move).** By `git grep -n -E 'REPO ?/|manifests|CHECKER_CHANGES|CATALOGUE_MAP'` over the module at HEAD and a read of each hit:
- The unit's own tests (the four new tests, the changed test, `polled`, `github_scan_id`, the `rename` variant of `prepare_gate`, HEAD :1886-2203) hold no digest, no PACKAGE and no count of the checkout: their counts (`(4 check runs from the workflows`, `({len(mains)} check runs`) come from the fixture's own workflows, and their only checkout reads are main's scripts/land.sh (:1914) and the engine's `*.py` copied into the fixture's main (:228). So their verdicts move only with gate.py, land.sh or the fixture: carry-1 adds three lines to `gate` (BASE :257, a carried signature's `regate`, reached only when the run stamp holds `carry`), ENGINE-ADMITS-CODEX changes `__main__.py`, `manifest.py` and `texts.py`, BANNER-WRAP `texts.py` and `write.py`; none of those lines is on the poll's path, but a merged-tree run is what decides it for whichever lands second.
- The module's tests that read the checkout's manifests folder, register or catalogue, re-derived at HEAD: :855 (`staging-1.toml`'s revert), :874-876 (`landing-engine.toml` and an `rglob` of every file under tools/landing, fed as numstat to the generator; it asserts the reversal's phrases, not a count), :889-895 (`landing-engine.toml` and the register's engine entry by a pattern), :915 (every `tools/landing/*.py` for network commands against `landing-engine.toml`'s allow list), :2673 (`staging-1.toml` and `landing-engine.toml` load) and :3837 (`merged.ledger(REPO)`, test_capability_ledger over the checkout's indexed files). None pins a count or digest that a unit adding a manifest moves. Two can move with another unit's code, not with this unit's: :915, if a landed unit adds a network command to an engine module that landing-engine.toml does not name (carry-1 adds tools/landing/proof.py), and :3837, with any unit's tracked files. 8191 cited :3820 for the last; at HEAD the `merged.ledger(REPO)` line is :3837.

## Item 4 · The both-sides set, the hand, the stand-ins, `check` and the dries

**Both-sides set** (scripts/bothsides_8201.py; NUL name lists, `LC_ALL=C comm -12`; evidence/bothsides.txt), against c6663adb0:
- `merge base a7da1b34d8b838444af227059b50637d62a519a5; main side 28 paths; head side 5 paths; intersection ['exchange/CHECKER_CHANGES.md']`
- `main side under tools/landing: ['tools/landing/manifests/j3-stale-recut.toml', 'tools/landing/manifests/rulings-record-a43.toml', 'tools/landing/manifests/suite-speed.toml']`
- `exchange/CHECKER_CHANGES.md: manifest row {'path': 'exchange/CHECKER_CHANGES.md', 'strategy': 'register-append', 'clean_ok': True}`
- Main did not move before the final dries (08:05:03Z: c6663adb0), so this set is the final one.

**The hand**: F/hand/exchange/session-2026-10-11-claude/ is a byte copy of REC (`cp -Rp`, rc 0; `diff -rq` against REC → rc 0; `find` for `*DOSSIER*` and `.env` → 0; 1,863 files), plus the four saves (`cmp` against W/8201/saves → rc 0 each) and my own save. My save for the final dries is made from this report as it stood before the final dries (its digest below); the rehearsal used a three-line placeholder draft (224 bytes, sha256 `e01bd819a6e20432…`).

**Stand-ins** (scripts/standins_8201.py after 8185's standins.py; fictional identity at example.edu, date 2026-11-12T00:00:00+05:30; evidence/standins.txt): (i) F/origin1.git, `main` = c6663adb0; (ii) F/origin2.git, `main` = `0ed4b06ca0d142054e8769a1c5ccaa6d584a716e`, one single-parent commit over c6663adb0 (`land: a fictional stand-in entry — STANDIN-8201 (#999)`, `main2 numstat 6	0	exchange/CHECKER_CHANGES.md`) appending fictional entry 56 and its landing note. In each, `claude/gate-poll-union-8179` and `claude/gate-poll-union-prep-8201` both at HEAD ee997c888 (`clone1 ls-remote: … ee997c8880d999bb93380ce0078c8207d65c56df	refs/heads/claude/gate-poll-union-8179 | ee997c8880d999bb93380ce0078c8207d65c56df	refs/heads/claude/gate-poll-union-prep-8201 | c6663adb0052e9f73a803e6d7faa188678e1d136	refs/heads/main … | porcelain 0`, and the same for clone2 with main 0ed4b06ca). Before any dry used (ii), over its commit (scripts/scans_8201.py; evidence/scans-standin2.txt): `push_scan exit 0 | push set c6663adb0..0ed4b06ca: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1 | walled paths: 0 | hits by class: none`; `wall_paths exit 0 | wall paths: 0 of 1 changed paths; control-character paths: 0`.

**`check` and `dry`** (scripts/dries_8201.py: main's engine from an archive of THAT stand-in's main, `PYTHONPATH=<archive> python3 -P -u -B -m tools.landing check|dry --manifest F/clone/tools/landing/manifests/gate-poll-union.toml --clone F/clone<i> --hand F/hand --tip ee997c8880d999bb93380ce0078c8207d65c56df [--out …]`, run from the empty folder F/empty by subprocess cwd):

Rehearsal (placeholder save; evidence/dries-rehearsal.txt), local date 2026-11-12:
- (i) `check exit 0 | local date Thu Nov 12 11:19:30 IST 2026 .. Thu Nov 12 11:19:37 IST 2026`: `CHECK: every pre-merge refusal passed for GATE-POLL-UNION on main at c6663adb0; register entry 56 is next; nothing written`; `dry exit 0 | … 11:19:37 IST .. 11:20:27 IST`: `PACKAGE b71eabf486254cf7 — the texts are in <HOME>/Work/libration-worktrees/gate-poll-union-prep-8201/out-rehearsal-1; the signing door's report must quote this line.`
- (ii) `check exit 0 | … 11:20:29 IST .. 11:20:37 IST`: `CHECK: every pre-merge refusal passed for GATE-POLL-UNION on main at 0ed4b06ca; register entry 57 is next; nothing written`; `dry exit 0 | … 11:20:37 IST .. 11:22:01 IST`: `PACKAGE 67d1c095a4d6c8ff — the texts are in <HOME>/Work/libration-worktrees/gate-poll-union-prep-8201/out-rehearsal-2; the signing door's report must quote this line.`
- Both: the register line `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 11 lines over \`a7da1b34d\` whole, no line dropped; a generated landing note numbers the entry`; no REFUSE line; clone porcelain after 0; the empty folder 0 entries.

Final dries (this report's pre-final save):
Run at 08:06:26Z..08:08:15Z (scripts/dries_8201.py final; evidence/dries-final.txt), local date 2026-11-12 before and after each, main re-read at 08:05:03Z (c6663adb0, unchanged). My save in the hand was made from this report as it stood just before these dries (`M-GATE-POLL-UNION-prep-8201-report.md`, 36836 bytes, sha256 `430f12bf0dce97ee0cb1692aa815007c5ece66e18c348697075466090e325db8`; that draft kept as evidence/FINAL-at-final-dries.md). Each PACKAGE below moves with this report's final bytes: the save root copies is of the final file, so root's own dry prints another PACKAGE.
- (i) main c6663adb0, engine archive of c6663adb0: `check exit 0 | local date Thu Nov 12 13:36:27 IST 2026 .. Thu Nov 12 13:36:32 IST 2026 | empty folder entries 0`:
  - `CHECK: every pre-merge refusal passed for GATE-POLL-UNION on main at c6663adb0; register entry 56 is next; nothing written`
  - `FINAL MAKER: exchange/session-2026-10-11-claude/M-GATE-POLL-UNION-prep-8201-report.md at sha256 430f12bf0dce97ee, pinned at this dry run (the manifest says at-dry)`
  - `dry exit 0 | local date Thu Nov 12 13:36:32 IST 2026 .. Thu Nov 12 13:37:19 IST 2026 | empty folder entries 0`
  - `PACKAGE 94313e3338a7ba61 — the texts are in <HOME>/Work/libration-worktrees/gate-poll-union-prep-8201/out-final-1; the signing door's report must quote this line.`
- (ii) main 0ed4b06ca (c6663adb0 plus fictional entry 56), engine archive of 0ed4b06ca: `check exit 0 | local date Thu Nov 12 13:37:21 IST 2026 .. Thu Nov 12 13:37:27 IST 2026 | empty folder entries 0`:
  - `CHECK: every pre-merge refusal passed for GATE-POLL-UNION on main at 0ed4b06ca; register entry 57 is next; nothing written`
  - the same `FINAL MAKER` line
  - `dry exit 0 | local date Thu Nov 12 13:37:28 IST 2026 .. Thu Nov 12 13:38:14 IST 2026 | empty folder entries 0`
  - `PACKAGE ba424cc013dd63a9 — the texts are in <HOME>/Work/libration-worktrees/gate-poll-union-prep-8201/out-final-2; the signing door's report must quote this line.`
- Both: the register line `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 11 lines over \`a7da1b34d\` whole, no line dropped; a generated landing note numbers the entry`; no REFUSE line in any of the four; clone porcelain after 0 (i) and 0 (ii); the banner-wrapped text holds door 8192's retelling once (`grep -c "Door 8192, its first read"` → 1 in each), 77 lines, longest 78 characters; the banner counts `2 carried door reports read it, of the 4 door reports the hand saved and this manifest names` (8192 and the signing door's placeholder). One local date, 2026-11-12, for every `check` and dry of this report, rehearsal included.

## Item 5 · Scans and screens

Engine tree for the two scans: F/engine-main, an archive of c6663adb0's tools/landing (usage lines read first). Each hit by kind and place:
- BASE..HEAD (evidence/scans-base-head.txt): `push_scan exit 0 | push set a7da1b34d..ee997c888: 24 objects {'commit': 3, 'tree': 14, 'blob': 7}; commits 3 | walled paths: 0 | hits by class: {'person-data:email': 3}`, `person-data:email: 3 at ['message ee997c888', 'message dbe2cd8d5', 'message 0d5a7f44c']`; `wall_paths exit 0 | wall paths: 0 of 5 changed paths; control-character paths: 0`; `person_terms exit 0 | person terms: NEW 0, INHERITED 0, over 24 new object(s) of a7da1b34d..ee997c888`.
- DOORED..HEAD (evidence/scans-dooredd-head.txt): `push_scan exit 0 | push set dbe2cd8d5..ee997c888: 6 objects {'commit': 1, 'tree': 4, 'blob': 1}; commits 1 | walled paths: 0 | hits by class: {'person-data:email': 1}`, `person-data:email: 1 at ['message ee997c888']`; `wall_paths exit 0 | wall paths: 0 of 1 changed paths; control-character paths: 0`; `person_terms exit 0 | person terms: NEW 0, INHERITED 0, over 6 new object(s) of dbe2cd8d5..ee997c888`.
- The address hit in my message, by main's packages/spine/pii.py per line: `message ee997c888 line 3: kinds ['email']; equals the Co-Authored-By trailer: True`. The two older messages' hits are the same trailer (doors 8185, 8191, 8192 mapped them).
- The installed screen in range mode, `r241_screen.py F/clone ee997c888 --frm BASE` (cwd W/8201/screen): `r241_range exit 0 | FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 3 | peak RSS bytes 350257152 | seconds 76.3`. NEW 0; the 13 rows are the doors' 13 at the same places (the manifest's two at :71 and :74, eight lines below DOORED's :63 and :66).
- `person_terms.py --file` over the four saves: `person terms: NEW 0 in 4 file(s)`, exit 0 (evidence/person-terms-saves.txt). Over this report and my save: `person_terms.py --file W/8201/FINAL.md <the four saves>` → `person terms: NEW 0 in 5 file(s)`, exit 0 (evidence/person-terms-final.txt), run on this report before this line and the screen's were filled in; my final save is screened the same way after this file is closed (COMPLETION.json, `final_save`).
- The screen in `--textfile` mode over this report: `r241_screen.py F/clone ee997c888 --frm BASE --textfile W/8201/FINAL.md` (cwd W/8201/screen), run before this line was filled in: exit 0, `FAILING HITS: 9 | by class: {'NEW': 4, 'PRIOR': 5} | T1 0 T2 9 | messages 0 | peak RSS bytes 332431360 | seconds 53.7`. The four NEW rows (line 120 len 40, 121 len 40, 130 len 40, 135 len 40) sit in the engine's PACKAGE sentence, quoted verbatim from the rehearsal (lines 120, 121) and final (lines 130, 135) dries as the brief asks; none in my own prose. Lines of this report holding a home path: 7 (the folder names given in full, which the engine's one home substitution covers); a tilde path: 0; a private temporary folder: 0.

## Item 6 · The overlap, for whichever lands second

Heads read at 05:52:31Z and again at 08:05:03Z (`ls-remote`: engine-admits-codex-cure-8190 `63028066f`, carry-1-8081 `596fa2305` both times, no banner-wrap branch on origin). BANNER-WRAP read from maker 8198's clone <HOME>/Work/libration-worktrees/banner-wrap-8198/clone read-only (`git rev-parse` there: `f55e66c4c01d31f7e60f1ab3f8e3d7556030dc82` at 05:52Z, `54a2ba21e4a53bdb6d519f6a80ef7381a5162b82` at 08:05Z, on `claude/banner-wrap-8198`; objects fetched into my clone as `refs/overlap/banner-wrap-8198` with `GIT_OPTIONAL_LOCKS=0`, nothing written in its clone). Each head's base on main by `merge-base <head> c6663adb0`; my hunks (BASE..DOORED, -U0) mapped onto that base's lines through the BASE..base diff (scripts/overlap2_8201.py; evidence/overlap.txt). Then `git merge-tree --write-tree --name-only HEAD <their head>` (evidence/mergetree-*.txt).

| head | its base | shared paths | my hunks at its base | theirs | meet or touch | merge-tree |
|---|---|---|---|---|---|---|
| ENGINE-ADMITS-CODEX `63028066f` | a7da1b34d | register, test module, catalogue | register append after :3481; test :1889, :1927, :2099-2100, :2110, :2118, :2129; catalogue :239, :290 | register append after :3481 (+20); test :215, :1760, :3787, :3788, :3898; catalogue append after :291 (+3) | register (both append at the end); catalogue :290 (mine, changed) and their insertion after :291 (one line apart) | exit 1, conflict in the register only |
| BANNER-WRAP `54a2ba21e` (clone, not origin; `f55e66c4c` at 05:52Z, same hunks) | c6663adb0 | register, test module, catalogue | the same at c6663adb0's lines | register append after :3515 (+14); test :3289 (+141); catalogue :27, :204 | none by lines; both append to the register | exit 1, conflict in the register only |
| carry-1 `596fa2305` | a7da1b34d | register, test module, catalogue, gate.py | as above; gate.py :3, :65, :284 | register append after :3481 (+18); test after :3775 (+616); catalogue append after :291 (+18); gate.py after :257 (+3) | register; catalogue :290 against their insertion after :291 | exit 1, conflict in the register only |

The answers, one line each:
- ENGINE-ADMITS-CODEX first: this unit replays (both add tests to test_landing_engine.py) and needs new `[[merge.file]]` rows for the test module and the catalogue beside the register row; the hunk that meets is the catalogue's :290 against their rows appended after :291.
- This unit first: ENGINE-ADMITS-CODEX replays (the same module) and needs rows for the test module and the catalogue beside its register row; the same catalogue hunk meets.
- BANNER-WRAP first: this unit replays (both add tests to the module) and needs rows for the test module and the catalogue beside the register row; no hunk meets by lines (catalogue :27, :204 against :239, :290).
- This unit first: BANNER-WRAP replays and needs the same two rows; no hunk meets. Its banner change moves the PACKAGE of any later dry of this unit, not its pass (8192's heading wraps under main's present rule).
- carry-1 first: this unit replays (both add tests to the module) and needs rows for the test module, the catalogue and gate.py beside the register row; the catalogue :290 against their rows after :291 meets; gate.py's hunks are 27 lines apart (their :257, my :284).
- This unit first: carry-1 replays and needs rows for the same three paths; the same hunks.
These rest on BANNER-WRAP's head as its maker's clone held it at 08:05Z; maker 8198 may move it, and its branch is not on origin.

## Item 7 · The sweep

Main gained, since BASE, 28 paths (`git diff --name-status BASE c6663adb0`): three landings' evidence folders, three manifests, the register (appended), exchange/RULINGS_2026-10-31.md (added), exchange/T3_TRAIL.md, fix_plan.md, session/HANDOFF_LOG.md, ARCHITECTURE_MAP.md, tools/stranger_sources.json, and five test files (db_util.py, test_db_template.py added, test_journey_3_failure_stale_approvals.py added, test_migration_release.py, test_process_export.py, test_suite_integrity.py). No engine module, no workflow, nothing under scripts/ or evals/, not gate.py, not the catalogue, not the engine's test module.
- By program (scripts/sweep_8201.py; evidence/sweep.txt): over the 166 lines the unit adds (the manifest's basis statement excepted), 14 distinct path tokens; main changed none of the paths they name but the register (append-only; the unit's entry lands after main's whole file) and tools/landing (three added manifests; the sentences that name tools/landing speak of its modules, and a manifest is not one); the one `path:line` cite read that way, exchange/RULINGS_2026-09-24.md:78, holds the same bytes at main as at BASE; exchange/RULINGS_2026-10-14.md (cited at :7 and :31 by separate fields) is diff-quiet BASE..main.
- Read by me: the register entry, the catalogue rows, gate.py's docstrings and comment and the test docstrings speak of gate.py, land.sh, the workflows, the evals files and the fixture, none of which main changed. No sentence is made false about behaviour, data or safety by what main gained. No STOP.
- For the wording ledger: the register entry's heading carries the provisional number 55 (`exchange/CHECKER_CHANGES.md:3483` at HEAD); main has since landed its entry 55 (its landing note at main's :3515), and the dries say `register entry 56 is next`. The heading calls itself provisional and the generated landing note numbers it, so it is not false.

## For root

1. **The fast-forward**: the real `check` needs origin's `claude/gate-poll-union-8179` moved from dbe2cd8d5 to ee997c8880d999bb93380ce0078c8207d65c56df. It is a clean fast-forward: my head's only parent is DOORED (`git log -1 --format='%H %P'` → `ee997c8880d999bb93380ce0078c8207d65c56df dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda`). The manifest's `[unit].branch` stays `claude/gate-poll-union-8179`. The commit lives in F/clone only.
2. **Saves to copy into REC** (W/8201/saves/; each body byte-equal to its writer's FINAL.md):
   - `M-GATE-POLL-UNION-8179-report.md` 45760 bytes `0e349af5929f0fd7df190aac5ec1dba6946db3fa5bb039bfe86be370e2746acb`
   - `DOOR-GATE-POLL-UNION-precheck-8185.md` 56534 bytes `54f258661c3e2c7395ce1c576231f9dba75a54ba88d75e3408f544171b5ec94d`
   - `DOOR-GATE-POLL-UNION-ordinary-8191.md` 80091 bytes `24fd64c5637166d272a5b6f3749c342fbb990851e865eefd1c7e27f40186b9af`
   - `DOOR-GATE-POLL-UNION-bypass-8192.md` 88631 bytes `b26d3fadcb3772c533033d9bb2a5d44d6a3f0709be31250067cd2f98576ad880`
   - `M-GATE-POLL-UNION-prep-8201-report.md`: written by `mksaves_8201.py 8201` from this report's final bytes, after this file is closed; its digest is in COMPLETION.json (`final_save`). The dries above pin the pre-final save, so root's own dry pins the final one and prints its own PACKAGE.
3. **Ledger rows**: the doors' six (8191 L1-L2, 8192 L1-L4) stand as root recorded them; I add one (item 7: the provisional 55).
4. **Overlap**: whichever of this unit, ENGINE-ADMITS-CODEX, carry-1 and BANNER-WRAP lands second replays the engine's test module and adds `[[merge.file]]` rows for the test module and the catalogue (and gate.py against carry-1) beside its register row (item 6).

## Gate and load waits

No gate wait: the watcher's log holds 155 readings, every one `absent` (`grep -c present` → 0), so no gate marker stood between 05:30Z and its last reading; the clock was not extended.
Load waits (the queue's lines in runs/queue.log; each ended by the rule's twenty-minute branch):
- `LOAD-WAIT before MT-314-test_landing_engine 2026-11-12T05:44:43Z..2026-11-12T06:04:45Z` (1,202 s), every reading 276.35 to 366.35.
- `LOAD-WAIT before MT-312-test_landing_engine 2026-11-12T07:09:35Z..2026-11-12T07:29:36Z` (1,201 s), every reading 204.42 to 385.72.
Total: 2 load waits, 2,403 s (40 min 3 s); they count against the clock. Dries, scans and git reads did not wait on the load.

## What the brief asked that I did not do, and what I could not establish

- No push, no pull request, no `run`, `gate` or `records` against anything but my own stand-ins (the brief forbids them).
- W/8191/FINAL.md and W/8192/FINAL.md were each read whole, in pages (8192's items 6-10 last).
- The 3.12 runs are the macOS venv, not CI's Linux image; a local green does not prove CI.
- BANNER-WRAP's overlap is against its maker's clone at 08:05Z, not a pushed head (none existed on origin).
- MT's proof counts main's symlinks equal as checked out, without hashing them; no unit path is a symlink.
- Whether the two runs' greens hold on CI's Linux 3.12: not established here.
- BANNER-WRAP's head moved inside my run: f55e66c4c at 05:52Z, 54a2ba21e at 08:05Z (two commits more, in its clone). I re-ran the overlap at 08:05Z: every shared path and hunk is the same (evidence/overlap.txt against evidence/overlap-0552Z.txt differ only in the head's sha); merge-tree still conflicts in the register only (evidence/mergetree-banner-wrap-8198-0805Z.txt).

## Slips

- At about 05:32Z one read command began with `cd /tmp` in a chain before `git ls-remote` (the brief forbids a `cd` in a chain); only `ls-remote`, `gh pr list` and `docker ps` ran there, each writing to W/8201/evidence; nothing was written in /tmp.
- My first stand-in (ii) appended entry 43 (I read the register's last heading, which is provisional, not its last landing note); I removed that stand-in, its clone and its ref before any dry or scan used it (evidence/standins-first-attempt-entry43.txt) and rebuilt with entry 56, the register's last landing note (55) plus one. The script prints that note's number cut by a slice (`landed max 5`); the number used is 56, as the CHECK lines show.
- My first overlap program (a copy of 8185's) took each head's merge base with BASE, which is BASE for a head cut on a later main, so its "their" side held main's own moves; kept as evidence/overlap-first-attempt-wrong-base.txt and not used; item 6 is from the rewritten overlap2_8201.py.
- My sweep program crashed once on a sort of `None` (nothing written); fixed and re-run.

## Commands and their result lines

1. `shasum -a 256 W/8201/BRIEF.md` → `eb13e3c31127e8d931cf7b1da1202cc8046f364a267dea8907a7c6061123b35e`.
2. `python3 -I -c "…open('W/8201/STARTED', 'x')…"` → `2026-11-12T05:30:11.272347+00:00`.
3. The preconditions' lines, the clone's and the stack check's: above.
4. `python3 -I scripts/mksaves_8201.py` → the four save lines of evidence/saves.txt (each `body == W/<n>/FINAL.md: True`).
5. `cp -Rp REC F/hand/exchange/` → rc 0; `diff -rq REC F/hand/exchange/session-2026-10-11-claude` → rc 0.
6. `python3 -B scripts/lane_8201.py F/hand F/engine-main F/clone c6663adb0… <four saves>` → rc 0, the four rows of item 1.
7. `python3 -B scripts/wrap8192.py F/engine-main F/hand …/DOOR-GATE-POLL-UNION-bypass-8192.md` → `WRAP OK | lines 6 | longest 77`.
8. `python3 -I scripts/records_8201.py F/clone/tools/landing/manifests/gate-poll-union.toml` → `records lines 51 .. 54 replaced by 12 lines`; `tomllib` load → `['door_tag', 'final_maker', 'globs', 'lane', 'not_carried']`; `grep -c "â"` → `0`.
9. `git -C F/clone commit -q -F evidence/commit-msg.txt` → rc 0, `ee997c8880d999bb93380ce0078c8207d65c56df dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda`; porcelain 0.
10. `python3 -I scripts/blobeq_8201.py F/clone DOORED HEAD` → `RESULT PASS`.
11. `git diff --quiet BASE c6663adb0 -- packages/spine/tests/test_landing_engine.py tools/landing ':!tools/landing/manifests'` → rc 0.
12. `python3 -I scripts/mt_8201.py F/clone F/mt c6663adb0 BASE HEAD` → `RESULT PASS`; `incwd.py F/mt python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit 0`.
13. `python3 -I scripts/bothsides_8201.py F/clone c6663adb0 HEAD` → item 4's lines.
14. `python3 -I scripts/standins_8201.py c6663adb0 HEAD` → evidence/standins.txt.
15. `python3 -I scripts/scans_8201.py standin2 c6663adb0 0ed4b06ca --no-terms`; `… base-head BASE HEAD --screen`; `… dooredd-head DOORED HEAD` → item 4's and item 5's lines.
16. `python3 -I scripts/dries_8201.py rehearsal 1 2` → item 4's rehearsal lines.
17. `python3 -I scripts/overlap2_8201.py F/clone c6663adb0 <three refs>` → evidence/overlap.txt; `git merge-tree --write-tree --name-only HEAD <ref>` → `merge-tree exit 1` and the register's conflict, for each.
18. `python3 -I scripts/sweep_8201.py F/clone c6663adb0` → evidence/sweep.txt.
19. `person_terms.py --file <four saves>` → `person terms: NEW 0 in 4 file(s)`, exit 0.
20. The queue: `nohup … python3 -u scripts/queue.py` (PID file runs/queue.pid 65684), jobs/01-MT-314 and jobs/02-MT-312 → the two lines of item 3; `touch jobs/STOP` after the second.
21. `git -C <8198's clone> rev-parse HEAD` → `54a2ba21e4a53bdb6d519f6a80ef7381a5162b82` (08:05Z); `GIT_OPTIONAL_LOCKS=0 git -C F/clone fetch -q <8198's clone> +refs/heads/claude/banner-wrap-8198:refs/overlap/banner-wrap-8198` → rc 0; overlap2_8201.py again → evidence/overlap.txt, equal to the 05:52Z reading but the head's sha.
22. `python3 -I scripts/mksaves_8201.py 8201` → `M-GATE-POLL-UNION-prep-8201-report.md | bytes 36836 | sha256 430f12bf0dce97ee0cb1692aa815007c5ece66e18c348697075466090e325db8 | … | body == W/8201/FINAL.md: True` (the pre-final save); `cmp` with the hand's copy → rc 0.
23. `python3 -I scripts/dries_8201.py final 1 2` → item 4's final lines.
24. `grep -c "â" FINAL.md` → 2: command 8's and this line's own quotations of that pattern; no mojibake.

COMPLETE
