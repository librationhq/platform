# BANNER DOOR — the cure landing's banner, land message and log entry

**Model:** Claude Fable 5.1. **Effort:** maximum. **Date:** 2026-09-11.
**Worker id:** `SPINE_TEST_WORKER=881`, mine alone; no container was started and none removed.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorA/`, removed at the close.
**Object:** `build/banner-cure.txt`, `build/land-msg-cure.txt`, and the `PYENTRY` log-entry
literal inside `build/free-tree-window-cure.sh`.

*I made none of this. I checked it. Every number below is one I produced, in a clone of the
founder's checkout under my own scratch; the founder's checkout was READ-ONLY and I ran
nothing in it. I never ran `build/fill-banner-cure.py --write` and I never ran
`build/free-tree-window-cure.sh` at all, in any mode.*

---

## §0 — THE OBJECTS, MEASURED FIRST

```
$ shasum -a 256 build/banner-cure.txt build/land-msg-cure.txt build/cure-package-pins.txt
521acb46449c3ae66bedcfc6da1c6d73360f5fddce180042158df88f094a219c  banner-cure.txt      5,882 bytes
91da17fe5e5c3b04f509b7a397dd7ea5548780356b335e4d16b1fd0a87348539  land-msg-cure.txt    4,809 bytes
f46e51f3391b2c73626f52ae83fe1a2b15cd6efbedd4a5953a82c5ae256f1e5f  cure-package-pins.txt  408 bytes
```

The banner and the land message match the digests and the byte counts the dispatch named,
to the byte. The banner is **955 words**, one paragraph per line, seven paragraphs. It carries
**zero** consecutive duplicated words under the window's own `PY4` rule (I ran that rule's
predicate over the banner's flattened text), so the guard that refused round 1 will not fire.

**The tooling is the bytes the scripts door signed off on.** Re-measured by me:

| file | sha256 (first 16) | scripts door ROUND 12 pinned |
|---|---|---|
| `build/free-tree-window-cure.sh` | `f647e623550e7314` | `f647e623550e7314` ✅ |
| `build/fill-banner-cure.py` | `75c5d1eece549ec4` | `75c5d1eece549ec4` ✅ |
| `build/banner-cure-draft.md` | `8dbe6aa3817d4540` | `8dbe6aa3817d4540` ✅ |
| `build/land-msg-cure-draft.txt` | `35ae67f51d0544a7` | `35ae67f51d0544a7` ✅ |

Nothing has moved since `SCRIPTS SAFE`.

**And the two rendered files reproduce from those drafts, live.** I re-executed everything in
`fill-banner-cure.py` above its `--write` block and reproduced the `--write` render in memory,
writing nothing:

```
banner render == build/banner-cure.txt  : True   5882 == 5882   sha256[:16] 521acb46449c3ae6
msg    render == build/land-msg-cure.txt: True   4809 == 4809   sha256[:16] 91da17fe5e5c3b04
MSGDIGEST marker value: 91da17fe5e5c3b04
```

**Every number in the banner is live against the package as it stands and `main` as it
stands.** Not one is typed.

The banner carries **exactly one** `⟢`-date, `2026-09-11`, and it is today. The window checks
that twice — line 93 against `date +%F` before anything is written, and again inside `PYENTRY`,
which refuses if the log entry's own stamp falls on a different day (*"midnight passed between
the two checks; re-fill"*).

`build/banner-cure-as-doored.txt` and `build/land-msg-cure-as-doored.txt` do **not** exist yet.
That is expected — the snapshots are the coordinator's act after this door returns — and it is
recorded so nobody reads their absence as drift.

---

## §1 — EVERY MARKER, RE-DERIVED BY ME

I ran `python3 build/fill-banner-cure.py` with no `--write` to see each derivation, then
measured each one myself, in my own clone, without using the fill's arithmetic.

| marker | fill | mine | how I got it |
|---|---|---|---|
| `EDITED` | 4 | **4** | all four staged paths `git cat-file -e main:<path>` → TRACKED |
| `TOTALPATHS` | 6 | **6** | 4 staged + `fix_plan.md` + `session/HANDOFF_LOG.md` |
| `HUNKS` | 13 | **13** | `diff -u <main blob> <staged>` per file: 1 + 1 + 1 + 10 |
| `ADDLINES` | 1080 | **1080** | `git diff --no-index --numstat`: 11 + 4 + 808 + 257 |
| `DELLINES` | 15 | **15** | the same: 5 + 0 + 0 + 10 |
| `TESTSOLD` / `TESTS` | 116 / 156 | **116 / 156** | `grep -cE '^[[:space:]]*def test_'`, both sides |
| `SEALEDCOUNT` | 12 | **12** | `awk '/^SEALED = \[/,/^\]/'` over `main`'s `tools/session.py`, 12 quoted entries, enumerated |
| `LOGTYPESOLD` | `pause`, `resume` | **the same** | `main:tools/session.py:2346` `LOG_TYPES = ("pause", "resume")` |
| `LOGTYPESNEW` | `pause`, `resume`, `landing` | **the same** | staged line 2493 |
| `LANDINGENTRIES` | 8 | **8** | headers in `main:session/HANDOFF_LOG.md`, counted by type |
| `PAUSEENTRIES` | 1 | **1** | the same — 9 entries in all, 8 `landing`, 1 `pause` |
| `NEWESTPAUSE` | 2026-09-07T01:54:44+0530 | **the same** | the only `pause`, at log line 21 |
| `ENTRIESAFTER` | 8 | **8** | headers at lines 43, 74, 104, 132, 168, 198, 225, 266 — all after line 21 |
| `GUARDCALLS` | 11 | **11** | `grep -c 'guard_path('` = **12** in the staged file, minus the one `def` = **11**; the twelve occurrences are lines 648 (def), 852, 873, 957, 1070, 1352, 1887, 1910, 2430, 2527, 2558, 3086 |
| `LOGLINES` | 312 | **312** | `wc -l` on `main`'s log |
| `NEWESTHDRLINE` | 266 | **266** | last `## 2026…` header |
| `ENTRYLINES` | 47 | **47** | 312 − 266 + 1 |
| `TAILSHORTBY` | 7 | **7** | 47 − 40; and driven: `tail -40` starts at log line **273**, 7 below the header, and contains **0** header lines |
| `SEALEDLANEOLD` / `NEW` | 0 / 1 | **0 / 1** | `grep -o 'sealed-lane' \| wc -l`, both sides |
| `MAINSHA` | 2961a1f | **2961a1f** | `git rev-parse --short main` = `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` |
| `PKGDIGESTS` | four | **four, all four match** | §5 below |
| `MSGDIGEST` | 91da17fe5e5c3b04 | **the same** | `shasum -a 256 build/land-msg-cure.txt` |
| `EDITEDNAMES` | the four names | **the same four** | `git ls-tree -r --name-only main` contains all four; no path is added |
| `LANDDATE` | 2026-09-11 | **2026-09-11** | today; the banner's first line carries **exactly one** `⟢`-date and it is that day |

**Twenty-four of the fill's thirty markers, in the twenty-four rows above** (`TESTSOLD`/`TESTS`
and `SEALEDLANEOLD`/`NEW` share a row each, so the table is 22 rows wide). The six not
re-derived here are `EDITEDNAMES`' formatting and the five the fill itself reports as unused —
the four `SHA_*` prefixes, which `PKGDIGESTS` supersedes and which appear in no draft.
**Every marker that reaches either artifact is one I produced.** The `GUARDCALLS` figure — the one the dispatch warns an
earlier draft got wrong — is the definition-excluded **call site** count, and the fill and the
window agree on it: the window's happy path prints `guard_path has 11 call sites`.

**The suite, run by me.** Package applied into my own clone, worker 881:

```
$ SPINE_TEST_WORKER=881 python3 -m unittest packages.spine.tests.test_session_tool
Ran 156 tests in 8.555s

OK
```

---

## §2 — THE BANNER, CLAIM BY CLAIM

### ¶1 — the head and the bookkeeping (9 claims, 9 driven)

| claim | verdict |
|---|---|
| *"4 tracked files are rewritten"* + the four names | ✅ all four exist at `main`, all four overwritten; nothing added |
| the four staged digests `a1db347c82c67872` / `a4b31ff3b9c17107` / `ade0af585421f6be` / `2019d45a46083935` | ✅ §5 |
| *"on `main` at `2961a1f`"* | ✅ §5 |
| *"land message `91da17fe5e5c3b04`"* | ✅ §5 |
| *"`session/HANDOFF_LOG.md` gains an entry and this banner is appended"* | ✅ the `PYAPPEND` heredoc appends the entry; the banner block is inserted at the `## Now` anchor and the read-back refuses if `fix_plan.md` loses a line (`del` must be 0) |
| *"**6 paths in all.**"* | ✅ 4 + 2 |
| *"13 hunks, 1080 lines added, 15 removed"* | ✅ measured, all three |
| *"goes from 116 to 156 witnesses"* | ✅ measured both sides |
| *"No sealed path is touched: the fill checks the package against all 12 entries of `tools/session.py`'s own `SEALED`, and the window checks again."* | ✅ the fill reads `SEALED` out of `main`'s own file and refuses on a hit; the window's `PYSEAL` reads `SEALED`, `NEVER_OPEN` and `NEVER_OPEN_SUBSTR` out of the **tree's** file, refuses an empty parse, and additionally refuses if the **staged** file changes any of the three lists |

*One wording note, not a refusal.* *"this banner is appended"* — the window **inserts** the
blockquote at the top of `## Now` and asserts `fix_plan.md` loses zero lines. "Appended" is this
campaign's word for append-only, and `fix_plan +92 −0` is what the window measures; the reader is
not misled, but "inserted" is the literal act.

### ¶2 — WHY THESE FIVE (7 claims, 7 driven)

| claim | verdict |
|---|---|
| *"The founder ordered the architecture verified by trying to break it rather than by re-reading its report."* | ✅ `build/verify/MATRIX.md`: *"Ordered by the founder on 2026-09-10: 'Verify the architecture by trying to break it, not by re-reading the report.'"* |
| *"drove them on bare machines and in a second harness"* | ✅ MATRIX's witness table: cold Claude boot, two cold Codex boots on two models, a bare-machine instrument run |
| *"the four defects named below, and the stale checkpoint its continuity finding named separately"* | ✅ MATRIX classifies **seven** defects; this landing cures 1, 2, 4, 5; the stale checkpoint is **not** among the seven — it is under *"THE CONTINUITY QUESTION, ADJUDICATED"* as *"THE UNCOVERED RISK, WHICH IS REAL AND UNDISCLOSED"*. The arithmetic is right and the banner takes no total |
| *"touch no sealed path and collide with no ruling of his"* | ✅ 0 sealed hits; ruling 6 of 2026-09-08 is **obeyed** by cure 5, not collided with |
| *"Everything else it found is left alone here and recorded in the campaign's own report, which rides a later landing"* | ✅ non-exhaustive, and the three uncured defects (3, 6, 7) are outside the package |
| *"the questions that are his to rule: the boot ritual …, the gstack preflight …, and the role that no code enforces"* | ✅ **three**, unnumbered. `build/verify/READINESS.md` § *"The three things you should decide"* names exactly these three and asks for rulings on three. Round 2's F-12 (*"the two questions"*) is cured |
| no self-contradiction with ¶7 | ✅ ¶2 says these are his and left alone; ¶7 says untouched. Round 1's F-5 self-contradiction is gone |

### ¶3 — THE CHECKPOINT (9 claims, 9 driven)

**Six are numbers, every one re-derived in §1:** `LOG_TYPES` before (`pause`, `resume`), `LOG_TYPES`
after (`pause`, `resume`, `landing`), **8** entries of type `landing` on `main`, **1** of type
`pause`, the newest pause's stamp **2026-09-07T01:54:44+0530**, and **8** entries recorded after
it. **Three need more than a count:**

* *"under the heading "WHERE THE PEN WENT DOWN … the one thing in this program nobody can
  re-derive from the tree""* — **verbatim, and honestly elided.** `main:tools/session.py`
  prints two separate lines, 2674 and 2675:
  `WHERE THE PEN WENT DOWN — the newest `pause` entry in %s, verbatim.` /
  `This is the one thing in this program nobody can re-derive from the tree.`
  The elided span is *"— the newest `pause` entry in %s, verbatim. / This is"*, and the `…` marks
  it. Both fragments are byte-exact. `exchange/THE_HANDOFF.md` elides the same span in the canon's
  own voice.
* *"It refused loudly when a checkpoint was absent and said nothing when one was stale."* — ✅
  the code door reproduced it: `STALE` appears **0** times in `main`'s whole `resume` output.
* *"Which entry it selects is deliberately unchanged; the defect was silence, not selection."* —
  ✅ **the banner does not claim re-selection.** The code door diffed `at = log["entries"].index(entry)`
  byte-identical to `main` and ruled disclosure-without-re-selection correct, because re-selecting to
  "the newest entry of any kind" would falsify the heading's second sentence.

### ¶4 — THE WALL (13 claims, 12 driven, 1 driven with a correction)

| claim | verdict |
|---|---|
| *"`session.py --state <path>` read a never-open path, echoed bytes of it in a parse error and would have written to it on `pause`"* | ✅ code door §2.1 drove all three, and found it worse than the maker showed: a **parseable** decoy is read, believed and echoed **twice** at exit 0 |
| *"the module's own docstring said the guard is called by every reader"* | ✅ `main:tools/session.py:575` — *"Refuse to open anything behind a §2.2 wall. Called by every reader."* |
| *"three more openings sat outside the guard — the state file at its default path, the log that `pause` and `resume` append to, and `status` on a repository that lacks its engineering file"* | ✅ staged lines 3086 (the ternary is **inside** the call, so the default branch is guarded), 2558, 852. The `status` shape is the code door's DELTA 3 §4, which **refuted its own round-2 sentence** to find it |
| *"Every opening that goes through the guard now passes it first — 11 call sites —"* | ✅ **and this is the cured wording.** Round 8's F-29 refused the earlier *"Every read and every write now passes the guard first"* as broader than the maker's own *"every read that goes through `guard_path`"*. The universal is gone from all three artifacts; I re-ran the check and found no universal (`every read`, `every write`, `all readers`) in any of them |
| *"a walled path exits 2 naming §2.2, with no content printed"* | ✅ `guard_path` raises `RuntimeError("REFUSED: … (§2.2)")` before `World()` is constructed; the code door's canary count is **0** in every refusing cell of a 36-vector matrix |
| *"Not guarded, by the maker's own account: the repository root given as `--repo` and the directory given as `--work` are not themselves tested against the wall"* | ✅ staged line 3057 `repo, repo_how = resolve_repo(args.repo)` and 3063 `work = os.path.abspath(...)`, neither guarded; maker DELTA 3: *"`--repo` **itself** is still not guarded … `--work` is unguarded"* |
| *"a hard link into a wall is still read and echoed at exit 0 (the inode is the wall's)"* | ✅ code door DELTA 4 R5 re-drove it on the staged tool: `e0 r0 **L2**`, inodes identical |
| *"a case-varying leaf that does not yet exist is allowed"* | ✅ maker, verbatim; code door DELTA 3 §5 drove it `e1 r0` on all three tools |
| *"The wall is tested on the case-folded whole path"* | ✅ the code's own comment: *"So the wall is tested against the FOLDED path as a whole."* |
| *"so a symlinked wall component, a case variant and a spelling that folds to a wall (`Doßier`, `İ`) refuse wherever the filesystem treats them as the wall"* | ⚠️ **behaviour TRUE, one classification misplaced — see below** |
| *"the `.env` rule is a substring rule and refuses `.envrc`, `.env.example` and any name containing `.env`, by `main`'s own constant"* | ✅ staged line 117 `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")` is byte-identical to `main`'s; code door DELTA 3 §5 drove `.envrc`, `.env.example`, `my.environment` all REFUSE and `envelope.toml` allow, on `main` and on the cure alike |
| *"A lawful state file, in the repository or outside it, is unaffected."* | ✅ eight legitimate `--state` spellings, exits `0 0 0 0 0 1 0 0`, `REFUSED:` zero times |
| *"Across eight legitimate spellings and twelve subcommands, the eight subcommands this landing does not change behave byte-for-byte as on `main`; the 32 runs that differ are exactly the four subcommands this landing changes."* | ✅ **and this is the cured wording.** Round 8's F-30 refused the earlier *"eight legitimate spellings behave byte-for-byte as on `main`"*. Code door DELTA 3 §7: 96 cells, `main` vs DELTA 3 → **64 byte-identical, 32 not**; the 64 are `status`/`verify`/`doctor`/`docket` × prose and `--json`, the 32 are `resume` and `verify --selftest` × prose and `--json`. Arithmetic re-derived: 8 + 4 = 12, 12 × 8 = 96, 64 + 32 = 96, 4 × 8 = 32 |

**The one correction. `İ` is not a spelling that folds to a wall.** Measured by me:

```
"Doßier".casefold()  -> 'dossier'   contains the wall DOSSIER          ✅
"İ".casefold()       -> 'i̇' (2 chars)  contains no wall of the six     ✗
"/İ/SHEETS/sub/f.toml".casefold() -> '/i̇/sheets/sub/f.toml'  contains /sheets/
```

The `İ` path refuses because of `SHEETS` — an ordinary **case variant** — and `İ` was the
character that broke the *index arithmetic* of an earlier draft of the loop. The code door says
so in its own words (DELTA ROUND 4, R2): *"`İ` folds to `i̇` and `ı` to `ı`; neither is a
substring of any wall's fold, so neither is in the pre-filter's alphabet at all. `İ` is a
**width** trap for the position walk — the DELTA 2 cure — not an alphabet one."* The banner's
**behavioural** claim is true and measured — code door DELTA 2's matrix has `İ/SHEETS/sub/f`
going `e2 r1 L0`, and DELTA 3 records *"`İ` (U+0130) and `ſ` (U+017F) rows **still refuse**"* —
and the parenthetical can be read as exemplifying the whole three-item list rather than only its
last member. **Named, not charged:** the honest example of a spelling that folds to a wall is
`Doßier` alone, or `Doßier` and `ſheets`.

**The trailing clause is the right hedge and it is load-bearing.** *"wherever the filesystem
treats them as the wall"* is exactly the guard's own oracle (`os.path.samefile` on device and
inode). Code door DELTA ROUND 3 built a genuinely case-sensitive APFS volume and measured 22
cells across two volumes with **zero** contract violations: on the case-sensitive volume
`SHEETS/`, `ſheets/`, `Doßier`, `DoẞIER`, `Dossier` and `Doßiers-notes` are all **allowed at exit
0**, and on the folding volume all are refused. The banner claims neither more nor less.

### ¶5 — THE SELF-TEST (5 claims, 5 driven)

| claim | verdict |
|---|---|
| *"`verify --selftest` exited 0 and printed its own success over a tree whose real rows were red"* | ✅ code door §3.2 quadrant 2: `main --selftest` = 0 on a 3-row-red tree; the cure = 1 |
| *"the one mode whose purpose is to prove the checker can fail was the mode that hid a live failure"* | ✅ the characterisation follows from the quadrant table |
| *"Both falsifications still run and the broken-instrument exit is untouched"* | ✅ the `return 2` path is above the change and unmodified; only `return 0` became `return 0 if real_bad == 0 else 1`. Quadrants 3 and 4 measure **2** on both tools |
| *"the command now carries the real tree's verdict as well as its own"* | ✅ `verify` alone on the same tree prints `3 FAILED.` and exits 1; `--selftest` now prints `SELFTEST OK …` **and** `AND THE TREE IS RED ANYWAY — 3 rows …` and exits 1 |
| *"`session/harness/bare-terminal.md` states the law it broke: "A check that cannot fail is not a check.""* | ✅ **attribution correct, and I read it wrap-safe.** `main:session/harness/bare-terminal.md` trap 6 **wraps across lines 132–133**; joined, it reads *"A check that cannot fail is not a check; falsify it once against a case you know is bad before you trust a green."* The clause is byte-exact; the banner terminates it with a full stop where the source has a semicolon and continues. Ordinary quotation of a clause; no misrepresentation |

**On the exit contract.** `tools/session.py`'s own docstring and `exchange/THE_HANDOFF.md:2050`
both give `verify` `0` clean / `1` drift or a refusal / `2` a broken instrument, and **neither
states a separate exit for `--selftest`**. Exit 0 with `3 FAILED.` on screen was the code
contradicting both. **The cure makes the code obey the canon, and no document is changed** — the
banner claims exactly that and nothing more.

### ¶6 — THE TWO DOCUMENTS (9 claims, 9 driven — five for `START_HERE.md`, four for §2.2)

`START_HERE.md`, the before, word for word, at `main` — step 1's fenced block:

```
   python3 tools/session.py status
   tail -40 session/HANDOFF_LOG.md
```

and the after, in the staged copy:

```
   python3 tools/session.py status
   awk '/^## /{e=""} {e = e $0 ORS} END{printf "%s", e}' session/HANDOFF_LOG.md
```

The diff is `+11 −5`, one hunk, entirely inside step 1. *"the log is 312 lines and the newest
entry's header sits at line 266, so that entry runs 47 lines and the prescribed command began 7
lines BELOW its header — no header, no timestamp and no commit"* — ✅ all four, and I drove the
last one: `tail -40` on `main`'s log starts at line 273 and contains **0** `## ` headers. *"It is
replaced by a command that prints the newest entry whole and does not rot as the log grows"* — ✅
the code door ran it in `sh`, `bash` and `zsh` and got 47 lines, 1 header, byte-identical to
`sed -n '266,$p'` **and** to `parse_log`'s own newest entry, and non-rotting across ten corpora.

`exchange/THE_HANDOFF.md` §2.2, the diff, whole — the only change to the file:

```
   (one hunk, at line 526 of `main`'s file: 6 lines of context in, 10 out)
 - **`exchange/founder-lane/`** (4 files) — his lane.
+- **`exchange/sealed-lane/`** (6 files) — his lane too, on **ruling 6** of
+  `exchange/RULINGS_2026-09-08.md` (Round 5, 2026-09-09): *"RULED: HIS, IN THE
+  §2.2 SENSE. NAME IT, NEVER OPEN IT."* `tools/session.py` carries it in
+  `NEVER_OPEN`.
 - Anything whose name contains **`DOSSIER`**; **`crucible/ANSWERS`**; any
```

* *"§2.2, the list a stranger is told to read for the walls"* — ✅ `### 2.2 His, in a stronger
  sense — do not even read` begins at `main` line 509; the insertion at 526 is inside it;
  `START_HERE.md` step 2 sends the reader to *"the walls you may never touch (§2)"*.
* *"named the sealed lane 0 times"* / *"now names it, 1 time"* — ✅ counted both sides.
* *"while `tools/session.py` and the founder's ruling 6 of 2026-09-08 both carry it"* — ✅
  `main`'s `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/",
  "/crucible/ANSWERS")`; and `main:exchange/RULINGS_2026-09-08.md`, under `## Round 5 —
  2026-09-09`, item 6 reads verbatim: *"**`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2
  SENSE. NAME IT, NEVER OPEN IT.**"* with *"six tracked files"* in its own body.
  *One compression, named:* the ruling was made and ratified **2026-09-09**, in a file named
  `RULINGS_2026-09-08.md`. *"ruling 6 of 2026-09-08"* names the file, not the day. The staged
  bullet itself carries the precise form (`(Round 5, 2026-09-09)`); the banner's shorthand is the
  file's own name.
* *"in the section's own form and with nothing else in it reworded or reordered"* — ✅ the diff is
  `+4 −0`, a pure insertion, placed immediately after the `founder-lane` bullet, in the same
  bold-backtick-path / `(N files)` / em-dash shape.

### ¶7 — WHAT THIS DOES NOT CLAIM (7 claims, 5 driven, 2 REFUSED)

| claim | verdict |
|---|---|
| *"It does not close the cross-machine gap: a pause still commits nothing"* | ✅ `main:fix_plan.md` — *"a pause writes into the working tree and is deliberately not committed on its own"* — and no hunk of this package touches a commit path |
| *"a resume on another machine is still exact only as of the last landing"* | ✅ `main:fix_plan.md`, verbatim (read wrap-safe): *"**Across machines a resume is exact only as of the last landing:**"* |
| *"which `fix_plan.md` has said since it was written"* | ❌ **REFUSED — see §8** |
| *"It does not touch the self-source hole, the report-only role, the boot ritual or the gstack preflight."* | ✅ none is in any of the four staged files. The gstack preflight lives at `AGENTS.md:261` / `CLAUDE.md:258`, both sealed and both absent from the package; the boot ritual named in ¶2 is the vault route out of the repository, which is untouched — this landing edits `START_HERE.md` step 1, the *other* boot path, and ¶6 says so plainly |
| *"It proves nothing about any harness the campaign did not drive"* | ✅ MATRIX's witness table drives Claude Code and Codex only |
| *"Cursor, Windsurf and every cloud runner remain unverified"* | ❌ **REFUSED for Cursor — see §8** |
| *"the record of what was and was not driven lands with the campaign's own reports, not with this banner"* | ✅ consistent with ¶2 |

---

## §3 — THE LAND MESSAGE, CLAIM BY CLAIM

**The message repeats the banner's numbers exactly, and I proved it as a set rather than by
eye.** Extracting every standalone integer from both rendered files: **the two sets are equal —
no number appears in one that does not appear in the other, in either direction.** The eighteen
distinct figure tokens they share are `4` (files), `6` (paths), `13` (hunks), `1080` (added),
`15` (removed), `116`, `156`, `12` (`SEALED`), `8` (landing entries / entries after / unchanged
subcommands / legitimate spellings), `1` (pause entry / sealed-lane after), `11` (call sites),
`32` (runs that differ), `12` (subcommands), `4` (changed subcommands), `312`, `266`, `47`, `7`,
`0` (sealed-lane before), and the stamp `2026-09-07T01:54:44+0530` — each checked present in both
as a standalone token. Only the claims that differ in kind are listed below.

| claim | verdict |
|---|---|
| subject line: *"cure: the instrument learns the landing type, the never-open wall holds for every reader and writer, …"* | ⚠️ *"for every reader and writer"* is the **universal that F-29 removed from the body**, surviving in the subject. It is a headline compression of a body that immediately names four unguarded openings; the body governs and the body is scoped. **Named, not charged.** The subject is also **181 characters** — the scripts door's F-9, carried as *"PARTIAL by design — agreed"* |
| *"four of the defects it returned, and the stale checkpoint its continuity finding named separately"* | ✅ same partition as the banner, same source |
| *"— the ellipsis is an elision, not the source's own punctuation —"* | ✅ round 1's F-6 cure. The message discloses the elision in line; the banner marks it with `…` and does not gloss it. Asymmetry, not contradiction |
| *"the founder's ruling 6 of 2026-09-08"* | ✅ same as the banner, same compression |
| *"NOT CLAIMED: the cross-machine gap stays open … as fix_plan.md has always said"* | ❌ **REFUSED — §8, the same defect as the banner's, one degree stronger** |
| *"The report-only role, the boot ritual and the gstack preflight are the founder's to rule"* | ✅ **three**, and the same three as the banner and the log entry |
| *"the self-source hole is a limit door.yml discloses in its own header"* | ✅ `main:.github/workflows/door.yml`, inside its header comment, line 39: *"THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS"*, and it spends eleven further lines on what it does not defend against. Round 1's F-7 (which called the self-source hole a fork) is cured |
| *"Nothing here proves anything about Cursor, Windsurf or any cloud runner, none of which the campaign drove."* | ✅ **TRUE, and it is the wording the banner should have used.** It claims only what the campaign did, not what is known. The 2026-09-10 campaign did not drive Cursor |
| trailer: `Co-Authored-By:` and `Claude-Session:` | ✅ present, one each |

---

## §4 — THE `PYENTRY` LOG-ENTRY LITERAL, CLAIM BY CLAIM

`build/free-tree-window-cure.sh` lines 299–360. I rendered the literal in isolation (substituting
placeholder values for `stamp` and `sha`) and read every sentence.

**Mechanics first.** The stamp is `datetime.now().astimezone()` and the entry **refuses** if its
date differs from the banner's `⟢` date — the midnight guard. The commit is
`git rev-parse --short HEAD` in the destination, and the script refuses if it is empty. The
duplication guard and the word floor both run before anything is written.

```
$ (the literal, rendered)   400 words
$ FLOOR in the script       394        # "the entry is a static literal and runs 400 words; floor = that minus six"
```

**The comment's number is the number: 400, and 394 = 400 − 6.** Exact.

| claim in the entry | verdict |
|---|---|
| header `## <stamp> · claude-code · landing` | ✅ the type `landing` is one the staged `LOG_TYPES` now names |
| *"**commit** `<sha>` — `git rev-parse --short HEAD` at the moment this entry was written, on `main`"* | ✅ that is literally the command the block runs; the window forces `main` and binds `HEAD` before it |
| *"**tree** `clean at <sha> when this landing opened`"* | ✅ the window refuses on a dirty tree before PHASE 1 |
| *"The five defects of the verification campaign that touch no sealed path and collide with no ruling."* | ✅ **consistent with the banner's partition, one degree coarser.** The banner splits four defects + one continuity finding; the entry aggregates all five under "the verification campaign", which is true (the continuity finding is that campaign's). No contradiction with either artifact |
| *"`LOG_TYPES` gains the `landing` type, which it had never named though the log is mostly landings"* | ✅ 8 of 9 entries; `git grep LOG_TYPES main` returns **one** line, the declaration — zero readers |
| *"`resume` now states above the entry it shows how many entries followed it, of what type, and how long ago it was written — it refused loudly on an absent checkpoint and said nothing on a stale one"* | ✅ same three components as the banner, same evidence |
| *"`--state`, the state file at its default path, the log that `pause` and `resume` append to, and `status` now all pass the never-open guard before anything is read or written"* | ✅ **four named openings, and `all` is scoped to them** — no universal survives |
| *"and the wall is tested on the case-folded whole path"* | ✅ the code's own phrase; the entry does **not** repeat the `İ` example, so §2's correction does not reach it |
| *"`--state` had read a walled path, echoed bytes of it in a parse error, and would have written to it on `pause`"* | ✅ |
| *"`verify --selftest` now carries the real tree's verdict as well as its own; it had exited 0 and printed its own success over a tree whose rows were red"* | ✅ |
| *"`START_HERE.md` step 1 no longer prescribes `tail -40`, which had begun inside the newest entry and showed no header, timestamp or commit"* | ✅ driven |
| *"`exchange/THE_HANDOFF.md` §2.2 now names `exchange/sealed-lane/`, which the founder's ruling 6 of 2026-09-08 and `tools/session.py` both carried and the wall list did not"* | ✅ |
| *"`packages/spine/tests/test_session_tool.py` carries the witnesses for the three code cures, each red against the previous bytes"* | ✅ **as the file's own vocabulary uses it.** The 40 new cases split into WITNESSes and cases carrying `# GUARD — passes against `main` too.` in the file itself; the code door measured **26 failures + 6 errors** against `main`'s tool with the staged suite, and the GUARDs are named as GUARDs, not as witnesses |
| *"Nothing landed before this is reverted; every rewritten file is `main`'s own copy with these hunks applied."* | ✅ the code door read every one of the 15 removed lines and accounted for each |
| *"The cross-machine gap is NOT closed here: a pause still commits nothing, and a resume elsewhere is exact only as of the last landing."* | ✅ — **and note this is the one artifact of the three that does not attach a false history to it** |
| *"**what is next** The founder's word on the stamp, docket item 0, which is the next act and is his."* | ✅ `main:session/STATE.toml`: `id = "stamp"`, `title = "0 · THE STAMP — the next act, and it is his"`, `status = "waiting-on-founder"` |
| *"Three defects are his forks and are not fixed here: the boot ritual …, the gstack preflight …, and the report-only role that no code enforces."* | ✅ **the same three as the banner and the land message** |
| *"The campaign's own reports and the record of which harnesses were and were not driven ride a later landing."* | ✅ — and it makes **no** claim about which harnesses are verified, so the §8 defect does not reach the log entry either |

**None of the three contradicts another on any figure or any fork.** The two divergences are of
strength, not of fact: the log entry aggregates "five defects" where the banner splits 4 + 1, and
the land message's subject line carries a universal its own body scopes.

---

## §5 — THE THREE BINDINGS OF §7, RE-MEASURED BY ME

These are what let the window refuse pins regenerated by hand, so I measured every one from the
bytes rather than reading it.

**Binding 1 — the four staged digests.**

```
$ shasum -a 256 build/cure/pkg/{START_HERE.md,exchange/THE_HANDOFF.md,packages/spine/tests/test_session_tool.py,tools/session.py}
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md
ade0af585421f6be2a7674e1242122f13cb1cbf3285cefa6dadd1315d8ef8c5c  packages/spine/tests/test_session_tool.py
2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b  tools/session.py
```

| path | mine (first 16) | in the banner | in `cure-package-pins.txt` (full) |
|---|---|---|---|
| `START_HERE.md` | `a1db347c82c67872` | ✅ | ✅ |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c17107` | ✅ | ✅ |
| `packages/spine/tests/test_session_tool.py` | `ade0af585421f6be` | ✅ | ✅ |
| `tools/session.py` | `2019d45a46083935` | ✅ | ✅ |

All four full digests in the pins are byte-equal to mine, and all four 16-hex prefixes appear in
the banner's first paragraph.

**Binding 2 — `main`.** `git rev-parse main` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`;
`--short` → `2961a1f`. The pins' first line reads `main  2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`
and the banner reads *"on `main` at `2961a1f`"*. ✅

**Binding 3 — the land message.** `shasum -a 256 build/land-msg-cure.txt` →
`91da17fe5e5c3b04f509b7a397dd7ea5548780356b335e4d16b1fd0a87348539`; the banner reads
*"land message `91da17fe5e5c3b04`"*. ✅ And the fill's `MSGDIGEST` marker, recomputed live in my
re-render, is the same value — so the digest in the banner is of the message that exists, not of
a message that once existed.

**All three bindings hold. The banner carries no digest the files do not have.**

*One structural note, carried from the scripts door and not a finding of mine:* the doored
banner's **prose** is bound to nothing — everything else is bound to it. That is precisely why
this door exists, and it is why the two refusals in §8 matter: nothing downstream will catch them.

---

## §6 — THE EIGHT ITEMS OF THE BRIEF'S CHARGE

| # | charge | outcome |
|---|---|---|
| 1 | every number | **24 of the fill's markers re-derived independently, in 22 rows** (§1). All agree. The `guard_path` **call site** count is 11 — 12 occurrences minus one `def` — and the fill and the window agree on it |
| 2 | the staleness sentence | **Quotation verbatim and honestly elided; the banner discloses only.** *"Which entry it selects is deliberately unchanged; the defect was silence, not selection."* No re-selection is claimed anywhere in any of the three artifacts |
| 3 | the wall paragraph | **Ten of eleven claims driven true; one classification misplaced (`İ`), behaviour still true.** The banner claims **less** than the brief's paraphrase: it says *"Every opening that goes through the guard now passes it first"*, not *"every read and every write"* — the F-29 cure — and it splits the byte-parity claim 64/32 rather than asserting whole-tool parity — the F-30 cure. **It carries three of the maker's seven uncovered shapes** (`--repo`, `--work`, hard link, absent case-varying leaf — four, counting `--repo` and `--work` separately) and omits three (the check-to-use race, Windows, and the branch-blind refusal sentence). None of the three omitted is an unguarded opening, and no banner sentence implies any of them is closed; the code door's own recommended banner wording named exactly three shapes and the banner carries a superset. **Disclosed, not charged** |
| 4 | the self-test sentence | **Driven against the canon's own exit contract** — neither `tools/session.py`'s docstring nor `exchange/THE_HANDOFF.md:2050` states a separate exit for `--selftest`, so the cure makes the code obey the canon rather than contradict it, and no document is changed. The quoted law is at `session/harness/bare-terminal.md`, trap 6, **wrapped across lines 132–133** |
| 5 | what the banner disclaims | **Four of six accurate; two refused (§8).** No self-contradiction between paragraphs: ¶2's *"including the questions that are his to rule"* is non-exhaustive and ¶7's *"does not touch … the gstack preflight"* no longer collides with it. Round 1's F-5 and round 2's F-12 are both cured |
| 6 | every universal; the strip rule; the retired claim strings; ten-digit ids | **§7 below.** Strip rule PASS; both retired claim strings **0 hits** in nine files; **no digit run of nine or more** anywhere in the banner, the message or the window |
| 7 | the three bindings | **All three re-measured by me and all three hold (§5).** The banner carries no digest the files do not have |
| 8 | the three forks and the two documents | **The banner, the land message and the log entry name the same three forks** — the boot ritual, the gstack preflight, the report-only role — and `READINESS.md` § *"The three things you should decide"* names those three. `START_HERE.md` step 1 and `exchange/THE_HANDOFF.md` §2.2, before and after, are printed word for word in §2 ¶6 |

---

## §7 — THE UNIVERSALS, THE STRIP RULE, THE STRINGS, THE IDS

**Every universal.** I searched all three artifacts for a universal quantifier over readers,
writers or openings. The body of the banner and of the message carry **none**: the guard sentence
is scoped by *"that goes through the guard"*, the parity sentence is scoped to *"the eight
subcommands this landing does not change"*, and the log entry's `all` is scoped to four named
openings. **One survives, in the land message's subject line** — *"the never-open wall holds for
every reader and writer"* — over a body that names four unguarded openings in its own wall
paragraph. Named in §3; the body governs.

**The strip rule — PASS.** Scanned both rendered files and the log-entry literal for sentences
about drafts, about doors' refusals as process, or about the coordinator's own conduct. Every
hit is one of three kinds, none of them the forbidden kind:

* the **instrument's** own refusals, which are findings — *"It refused loudly when a checkpoint
  was absent"*, *"a walled path exits 2"*, *"refuses `.envrc`"*;
* `door.yml` as a **filename**;
* one attribution of provenance — *"Not guarded, **by the maker's own account**"*. A maker is not
  a draft, not a door-as-process and not the coordinator; the phrase carries load, since it says
  the disclosure is the package author's own rather than the banner's discovery. **Passes as
  written**, and recorded as the one place the banner names an internal role.

No sentence in any of the three mentions a draft, a round, a refusal by a door, or this
coordinator.

**The two retired claim strings — PASS, 0 hits everywhere.** Extracted mechanically from the
`A40-RETIRED-CLAIM` sentinel lines in `main:packages/spine/tests/test_corpus.py` and counted
**without printing any of them**. My extraction is deliberately over-broad (4 candidate strings,
a superset of the 2):

```
build/banner-cure.txt            hits: 0      pkg/START_HERE.md            hits: 0
build/land-msg-cure.txt          hits: 0      pkg/exchange/THE_HANDOFF.md  hits: 0
build/banner-cure-draft.md       hits: 0      pkg/tools/session.py         hits: 0
build/land-msg-cure-draft.txt    hits: 0      pkg/test_session_tool.py     hits: 0
build/free-tree-window-cure.sh   hits: 0
```

**They are absent from this report as well, and I checked rather than assumed.** My four-string
superset produces exactly **one** hit in this file, and it is not one of the two: it is the
**17-character sentinel token** (`A40-RETIRED-CLAIM`), which I name deliberately, twice, as the
extraction method — the same way the code door and the scripts door name it in theirs. The two
strings declared in the `stale = (…)` tuple at `test_corpus.py` lines 2919 and 2920 are **0 hits
in this report**, and I have referred to them only by that location.

**Ten-digit ids — PASS, and I state the measurement rather than a slogan.** In the banner, the
land message and the window: **no digit run of nine or more characters exists at all**, so the
question of dotting one never arises. The banner carries each staged digest at 16 hex, and the
longest decimal run inside any of those four prefixes is eight (`46083935`, inside
`2019d45a46083935`).

**This report is a different case and I will not claim otherwise.** It prints four sha256 digests
at full 64-hex width, and inside that hex sit four decimal runs of nine to twelve digits — two of
them exactly ten. **None is a standalone ten-digit run** (`(?<![\w.])\d{10}(?![\w.])` returns
zero over this file), because in every case the surrounding hex blocks the boundary. **A digest
is written whole or it is not a digest**, and dotting one would corrupt the one thing in this
report whose byte-exactness matters most.

**And I stepped in the trap while writing that sentence, which is the part worth recording.** A
draft of this paragraph listed those four runs **standalone**, as evidence that they existed. The
repository's own screen flipped immediately: `spine.pii.non_fictional_pii` went from `[]` to
`['phone']` and `addresses_a_person` from `False` to `True` — on runs that read clean seconds
earlier inside their digests. The code door's round 1 recorded exactly this and I read it before I
began: *"A ten-digit run is safe where it lives and unsafe the moment a door quotes it out."* I
quoted them out anyway, to illustrate the point, and the oracle refused me. **They are described
above and nowhere written out**; a reader who wants them can take them off the digests in §0 and
§5, where they are load-bearing.

**The repository's own PII oracle, run on this report** in my clone under worker 881, because a
regex is not the oracle here — mine had said PASS while the repository's said `phone`:

```
spine.pii.non_fictional_pii(<this report>)   -> []
spine.pii.addresses_a_person(<this report>)  -> False
$ SPINE_TEST_WORKER=881 python3 -m unittest packages.spine.tests.test_pii
Ran 14 tests in 14.712s ... OK
```

**That screen fired twice on me before it read clean, and both firings are above.**
`addresses_a_person` read **True** on my first draft on one at-sign, in a `diff` hunk header I had
quoted in §2 ¶6 — I replaced the header with its line numbers in words rather than explain the
at-sign away, and the file now carries **zero** at-signs, matching the convention the maker's
report and the code door both keep. Then `non_fictional_pii` read `['phone']` on the four quoted
digit runs, described above. **A screen that has never gone non-zero is not a screen, and mine
has gone non-zero twice.**

---

## §8 — WHAT I REFUSE

### REFUSAL 1 — *"Cursor, Windsurf and every cloud runner remain unverified"* is false for Cursor, and the same commit ships the file that says so

The banner, ¶7, verbatim:

> *"It proves nothing about any harness the campaign did not drive: **Cursor, Windsurf and every
> cloud runner remain unverified**, and the record of what was and was not driven lands with the
> campaign's own reports, not with this banner."*

The premise is true — the 2026-09-10 campaign drove Claude Code and Codex and no other. **The
consequent is not.** Three artifacts at `main` refute it, and I read all three:

1. **`main:exchange/THE_HANDOFF.md` §6 — the file this landing rewrites**, verbatim:

   > *"**Three of the harnesses have been driven on this machine** — `codex-cli 0.145.0`,
   > `2.1.261 (Claude Code)`, and Cursor CLI `2026.09.02-c22c1a3` as of 2026-09-08."*

   and, two sentences later, *"This sentence read "only two" until Cursor was installed and
   driven, and driving it found a defect in its own adapter."* **I confirmed the sentence
   survives byte-for-byte into the staged copy** (found at flat-text offset 77,532 of
   `build/cure/pkg/exchange/THE_HANDOFF.md`; the package's only change to that file is the
   four-line §2.2 bullet).

2. **`main:session/harness/cursor.md` — the adapter for the very harness named** — carries in its
   own header: *"**Driven on this machine 2026-09-08** against merged `main`: CLI
   `2026.09.02-c22c1a3`, both `agent` and `cursor-agent` on `PATH`, logged in."* And
   `THE_HANDOFF.md` §6's own law, in the same paragraph as the count, is *"read the adapter's own
   header for each tool rather than this line"* — the adapter's own header says **DRIVEN**.

3. **`build/COORD-CURSOR_VERIFIED_2026-09-08.md`**, the campaign's own coordination record:
   *"Three of eight adapters are now driven against merged `main`: `claude-code`, `codex`,
   `cursor`"*, with a canary (`ZUCCHINI-7734`) proving the rule file fires at boot and a
   three-arm control proving the resume survives its absence. And the campaign's own
   `build/verify/PROMISES.md` records a promise whose hedge reads *"this is a positive empirical
   proof, **on Cursor only**."*

**Where the false sentence comes from, and why no earlier door caught it.** It is a faithful
relay of `build/verify/READINESS.md`'s harness table — *"**Cursor, Windsurf** | **NOT VERIFIED** |
adapters are landed and well-formed; **neither application was ever driven**"* — and the scripts
door's round 1 checked the banner against exactly that source and passed it: *"the disclaimer
matches its source exactly."* It does. **The source is what is wrong**, and `MATRIX.md`'s own
version of the line is scoped correctly (it sits under *"WHAT I COULD NOT TEST, AND WHY"*, where
it means "by me"); `READINESS.md` dropped the scope and added *"ever"*, and the banner inherited
the unscoped form.

**Why this is a refusal and not a note.** The banner is the permanent record; it goes into
`fix_plan.md` in the same commit that rewrites `exchange/THE_HANDOFF.md`. That commit would ship,
in two of its six paths, opposite claims about the same fact — and the one in `fix_plan.md` is
the newer, so a later reader resolves the conflict the wrong way. This is the campaign's own
named defect — a hedge that does not survive a relay — committed in the artifact that records
the campaign that exists to catch it.

**The fix is one clause, and the sibling artifact already has it.** The land message reads
*"Nothing here proves anything about Cursor, Windsurf or any cloud runner, **none of which the
campaign drove**"* — a claim about what the campaign did, which is true. Give the banner the same
scope: *"…Cursor, Windsurf and every cloud runner were not driven by it"*, or *"…remain
unverified **by this campaign**"*. Nothing else in the paragraph needs to move.

### REFUSAL 2 — *"which `fix_plan.md` has said since it was written"* / *"as fix_plan.md has always said"*

Banner ¶7: *"a resume on another machine is still exact only as of the last landing, **which
`fix_plan.md` has said since it was written**."*
Land message: *"a resume elsewhere is exact only as of the last landing, **as fix_plan.md has
always said**."*

**The substance is true and I drove it.** `main:fix_plan.md` carries, read wrap-safe:
*"**Across machines a resume is exact only as of the last landing:** a pause writes into the
working tree and is deliberately not committed on its own…"*

**The history is false, and I measured it:**

```
$ git log --oneline --diff-filter=A -- fix_plan.md   (tail)
1ddf181  2026-07-31  THE BUILD OPENS — the first §19 campaign seated whole (D-077)
$ git log --oneline -S"exact only as of the last landing" -- fix_plan.md   (tail)
3bf4f8a  2026-09-07  architecture: the campaign becomes harness-agnostic — …
$ git log --oneline -- fix_plan.md | wc -l
457                    (no deletion, no rename in that history)
```

`fix_plan.md` was written on **2026-07-31**. The sentence entered it on **2026-09-07** — 38 days
and roughly 450 commits of that file's own history later. *"since it was written"* is false, and
*"always"* is false a degree more strongly.

**This one is small and it is exactly the species this campaign refuses.** The campaign's own
source makes no such claim — `MATRIX.md` says only *"It is stated in three committed documents —
`fix_plan.md:1046` says…"*. A temporal universal was added downstream, to a true fact, for
emphasis, in the permanent record. **The fix is deletion:** *"…which `fix_plan.md` discloses"* /
*"as fix_plan.md discloses"*, in both artifacts. The log entry, which makes the same disclosure
with no history attached, needs nothing.

### What I looked hard at and do NOT refuse

* **The `İ` example** (§2 ¶4). The behaviour is measured true; the classification is misplaced;
  the log entry does not repeat it. A one-word repair if the drafts are reopened for §8 anyway:
  drop `İ` from that parenthetical, or move it into *"a case variant"*.
* **The land message's subject line.** *"holds for every reader and writer"* is a headline
  compression the body immediately scopes; **181 characters** is the scripts door's F-9, carried
  as agreed.
* **Three of the maker's seven uncovered shapes are not in the banner** (the check-to-use race,
  Windows, the branch-blind refusal sentence). None is an unguarded opening; no sentence implies
  any is closed; the code door's own recommended banner wording named three shapes and the banner
  carries four.
* **"this banner is appended"** where the window inserts at the `## Now` anchor with `−0`.
* **"ruling 6 of 2026-09-08"** for a ruling made in Round 5 on 2026-09-09, in a file of that
  name. The staged document itself carries the precise form.

---

## §9 — THE HEDGES, CARRIED VERBATIM

Two, both required by my brief, both carried here in the words their authors used:

1. **The maker could not run on a case-sensitive volume.** `build/cure/MAKER-REPORT.md`,
   `## DELTA 3`, *DEVIATIONS AND TRAPS, DISCLOSED*, item 6, verbatim:

   > *"**I did not build a case-sensitive volume for this round.** DELTA 2 did, and its result
   > stands: cases 7 and 8 are filesystem-independent and case 9 takes its no-refusal branch
   > there. My three volume-conditional new cases are written to the same pattern and take the
   > same branch, but **I did not run them on a case-sensitive volume and I do not claim to
   > have.**"*

   **What closes the gap is the code door, not the maker.** `build/cure/doors/code-door-cure.md`,
   `## DELTA ROUND 3` §1: *"**I BUILT THE CASE-SENSITIVE VOLUME THE MAKER COULD NOT**"* — an
   `hdiutil` case-sensitive APFS image, 22 correctness cells across two volumes with zero contract
   violations, 74 fold variants exact on both, and `155 OK (skip 1)` on both interpreters with
   `TMPDIR` on that volume. The banner's trailing clause — *"wherever the filesystem treats them
   as the wall"* — is the hedge the maker's own limit requires, and it is what the code door
   measured.

2. **The branch-blind refusal sentence is NOT cured.** `build/cure/doors/code-door-cure.md`,
   `## DELTA ROUND 3` §6, heading verbatim: *"**THE BRANCH-BLIND REFUSAL SENTENCE, NOT CURED. I
   ACCEPT THE DEFERRAL.**"* — and its body: *"`_walled` would have to return the wall it matched
   instead of a boolean, and both raise sites would have to consume it — in a landing whose stated
   invariant is byte-parity… **Accepted, third round running, still unclaimed.**"* A hand refused
   because its path collides by case with a directory it has never heard of reads the same
   sentence as one that spelled a wall outright. **No artifact of this landing claims otherwise**,
   and none of the three names it either.

---

## ACCOUNTING

* **Claims driven: 86**, and here is the split, because a count that does not enumerate its own
  members is the defect this campaign refuses.
  * **Banner: 59**, one row or bullet each, paragraph by paragraph in §2 —
    **9 + 7 + 9 + 13 + 5 + 9 + 7**. Of those, **56 hold**, **1 holds with a named correction**
    (the `İ` example, §2 ¶4), and **2 are REFUSED** (§8).
  * **Land message: 9** claims of its own, in §3 — **8 hold, 1 is REFUSED** (the same history
    claim as the banner's). Its numbers are not counted again here: the two artifacts' sets of
    standalone integers are **equal**, proved rather than sampled (§3).
  * **`PYENTRY` log entry: 18** claims, in §4 — **all 18 hold.** Its word floor and its midnight
    guard were measured besides: the rendered literal is **400 words** against `FLOOR = 394`, and
    the comment's *"runs 400 words; floor = that minus six"* is exact.
* **Claims refused: 2**, both in §8, both in the banner, one of them also in the land message.
* **The three bindings all hold**, re-measured from the bytes (§5). The banner carries no digest
  the files do not have; the pins are byte-equal to my own `shasum` on all four staged files and
  on `main`.
* **The tooling has not moved since `SCRIPTS SAFE`**: all four digests byte-identical to the
  scripts door's ROUND 12 table. The rendered banner and message reproduce byte-for-byte from the
  doored drafts, live, against the package and `main` as they stand.
* **The founder's checkout was READ-ONLY.** I ran nothing in it — not `status`, not `rev-parse`.
  Everything that executed ran in `git clone -q` copies under
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorA/`, now removed. I never ran
  `fill-banner-cure.py --write`; I reproduced its render in memory instead. **I never ran
  `build/free-tree-window-cure.sh`, in any mode, at any point.** I entered no other directory
  under `…/tmp/`. I ran `session.py resume` nowhere.
* **`SPINE_TEST_WORKER=881`**, mine alone; no container started, none removed. Suite:
  `Ran 156 tests … OK`.
* **`__pycache__` under `build/`:** one pre-existing directory,
  `build/__pycache__/doors-provenance.cpython-314.pyc`, dated 2026-09-10 22:54 — **not mine**,
  present before I began and unchanged after. I created none: my fill run and my re-render both
  execute source rather than importing it.
* **Never opened at any point:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
  anything named `DOSSIER`, `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs`. I did not
  `ls` the sealed lane; the `(6 files)` count in the staged §2.2 bullet is ruling 6's own word
  (*"six tracked files"*), independently re-derived by the code door with a count that printed no
  filename. **No key, token or person-datum appears above** — proved with the repository's own
  screen, not a regex of mine: `spine.pii.non_fictional_pii` → `[]`, `addresses_a_person` →
  `False`, `test_pii` → `Ran 14 tests … OK` under worker 881 (§7). No standalone ten-digit run
  appears above; the runs that do exist are inside 64-hex sha256 digests, written whole. No model
  call, no GitHub post, no network.
* **This report is the one thing I wrote.**

---

**The tooling is sound and the numbers are true. Every marker that reaches either artifact re-derives, three bindings
hold, the two universals the scripts door refused are gone from every body, the strip rule and
both string screens are clean, and the log entry — the one artifact of the three that neither
counts harnesses nor dates a disclosure — is true in all eighteen of its claims. What fails is
prose, in the paragraph whose whole job is to say what the landing does not claim: it tells a
future reader that Cursor is unverified while the same commit ships the adapter and the handoff
document that record it driven on 2026-09-08, and it attaches a history to `fix_plan.md` that
`fix_plan.md`'s own log refuses by 38 days. Both are one clause each, and the land message
already carries the correct scope for the first. Re-fill, re-door, re-snapshot.**

BANNER REFUSED

---

## DELTA ROUND — 2026-09-11 01:55 IST

*Door: **Claude Fable 5.1**, effort: **maximum**. Round 1 above is untouched. Worker id
**881**, mine alone; no container started, none removed. Scratch re-created at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorA/`, removed at the close. The founder's
checkout was READ-ONLY and I ran nothing in it; everything that executed ran in a
`git clone -q` copy. I never ran the fill with `--write` and I never ran
`build/free-tree-window-cure.sh`, in any mode.*

### R0 — THE BYTES, AND WHAT DID NOT MOVE

```
banner-cure.txt          ad2a719c69bc4e17   6,014 bytes   (was 521acb46449c3ae6, 5,882)
land-msg-cure.txt        b6d896c6961d8b52   4,800 bytes   (was 91da17fe5e5c3b04, 4,809)
cure-package-pins.txt    f46e51f3391b2c73     408 bytes   UNCHANGED
banner-cure-draft.md     4c46645b225e39f6   6,097 bytes
land-msg-cure-draft.txt  bb4e892f2c6ab0cc   4,899 bytes
free-tree-window-cure.sh f647e623550e7314  26,582 bytes   UNCHANGED — still the SCRIPTS SAFE bytes
fill-banner-cure.py      75c5d1eece549ec4  12,441 bytes   UNCHANGED
```

All five claimed digests match. **The package did not move** — `2019d45a46083935`,
`ade0af585421f6be`, `a1db347c82c67872`, `a4b31ff3b9c17107`, byte-identical to round 1 — so the
pins are unchanged, correctly, and every code-door verdict carries by sha identity rather than by
re-driving. **The window and the fill did not move either**, so `SCRIPTS SAFE` still stands on
the bytes it was given, and the `PYENTRY` literal is the same one I drove in §4.

**Both files re-render live, byte-for-byte**, from the new drafts against the package and `main`
as they stand — I re-executed the fill above its `--write` block and reproduced the render in
memory, writing nothing:

```
banner render == build/banner-cure.txt  : True   6014 == 6014   sha256[:16] ad2a719c69bc4e17
msg    render == build/land-msg-cure.txt: True   4800 == 4800   sha256[:16] b6d896c6961d8b52
MSGDIGEST marker: b6d896c6961d8b52   GUARDCALLS: 11   MAINSHA: 2961a1f   LANDDATE: 2026-09-11
```

Banner: **972 words** (was 955), **zero** consecutive duplicated words under the window's `PY4`
rule, **one** `⟢`-date and it is today, and the window's presence sentinel
(`THE INSTRUMENT LEARNS THE LANDING TYPE`) still resolves wrap-safe.

### R1 — THE TWO REFUSALS. **BOTH CURED.**

**REFUSAL 1 — Cursor. CURED, and the replacement is itself four claims, each driven.**
*"Cursor, Windsurf and every cloud runner remain unverified"* is gone from the banner (`0`
occurrences of `remain unverified` in all three artifacts). It now reads:

> *"It proves nothing about any harness the campaign did not drive: **Cursor (driven on this
> machine on 2026-09-08 by an earlier session, as `exchange/THE_HANDOFF.md` §6 records, and not
> re-driven by this campaign)**, Windsurf and every cloud runner; the record of what was and was
> not driven lands with the campaign's own reports, not with this banner."*

| the new clause claims | driven against |
|---|---|
| *"driven on this machine"* | `main:session/harness/cursor.md`, its own header: *"**Driven on this machine 2026-09-08** against merged `main`: CLI `2026.09.02-c22c1a3`…"* |
| *"on 2026-09-08"* | the same, and §6's *"as of 2026-09-08"* |
| *"by an earlier session"* | the drive predates this campaign, which `build/verify/MATRIX.md` dates to the founder's order of **2026-09-10** |
| *"as `exchange/THE_HANDOFF.md` §6 records"* | ✅ **and I checked it in the STAGED copy, not only at `main`.** The sentence sits at **line 1448** of `build/cure/pkg/exchange/THE_HANDOFF.md`, under the heading at line 1429, `## §6 · THE TRANSLATION — what is true in every harness, and where the detail lives`. Wrap-safe read: *"**Three of the harnesses have been driven on this machine** — `codex-cli 0.145.0`, `2.1.261 (Claude Code)`, and Cursor CLI `2026.09.02-c22c1a3` as of 2026-09-08."* **The citation points at a file this landing itself ships, and the pointer is exact** |
| *"and not re-driven by this campaign"* | `MATRIX.md`'s witness table carries no Cursor row, and its *"WHAT I COULD NOT TEST"* names Cursor |

**The contradiction is gone in the direction that matters.** The banner and
`exchange/THE_HANDOFF.md` now say the same thing about Cursor in the same commit — and the banner
does more than avoid the collision, it points a reader at the sentence. *One line worth knowing:*
§6's own law two sentences on is *"A count of what has been verified is a count that a later
verification falsifies, so read the adapter's own header for each tool rather than this line."*
The banner cites the count rather than the adapter — **and the adapter agrees**, which I checked
rather than assumed.

**REFUSAL 2 — the false history. CURED, in both artifacts.**

```
"since it was written"   banner 0   land message 0   log entry 0
"has always said"        banner 0   land message 0   log entry 0
```

Banner: *"…still exact only as of the last landing, **which `fix_plan.md` discloses**."*
Land message: *"…exact only as of the last landing, **as fix_plan.md discloses**."* The claim now
asserts only what I measured at `main` — `fix_plan.md` carries *"**Across machines a resume is
exact only as of the last landing:**"* — and no history at all.

### R2 — THE TWO NAMED ITEMS. **BOTH CURED.**

**The `İ` classification.** Now: *"a symlinked wall component, a case variant, a spelling that
folds to a wall (`Doßier`) and **a spelling whose fold changes width (`İ`)** refuse wherever the
filesystem treats them as the wall."* **Four kinds, and the fourth is now the right name for
it** — measured by me:

```
"Doßier".casefold() -> 'dossier'        contains the wall DOSSIER          -> folds TO a wall
"İ".casefold()      -> 'i̇'  (1 char -> 2)  contains no wall of the six    -> changes WIDTH
```

That is exactly the code door's own distinction (`## DELTA ROUND 4`, R2): *"`İ` is a **width**
trap for the position walk — the DELTA 2 cure — not an alphabet one."* Both still refuse where the
filesystem folds — code door DELTA 2's matrix has `İ/SHEETS/sub/f` at `e2 r1 L0`, DELTA 3 records
*"`İ` (U+0130) and `ſ` (U+017F) rows **still refuse**"* — and the trailing hedge is unchanged.

**The head and the subject.** *"THE WALL HOLDS FOR EVERY READER AND WRITER"* →
*"**THE WALL HOLDS AT EVERY GUARDED OPENING**"*; the message's subject the same. **The F-29
universal is now absent from every artifact, headline included.** Scanned all three for any
universal over readers, writers, openings or callers:

* **banner** — two hits, both correct: *"the module's own docstring **said** the guard is called
  by every reader"*, which is past tense and is the **defect being described**, quoted from
  `main:tools/session.py:575`; and *"Every opening that goes through the guard now passes it
  first"*, the scoped F-29 cure.
* **land message** — the same two, same readings.
* **log entry** — **none**. Its `all` is scoped to four named openings, as in round 1.

### R3 — THE THREE BINDINGS, RE-MEASURED ON THE NEW BYTES

| binding | mine | in the doored banner | in the pins |
|---|---|---|---|
| `START_HERE.md` | `a1db347c82c67872…` | ✅ | ✅ byte-equal |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c17107…` | ✅ | ✅ byte-equal |
| `packages/spine/tests/test_session_tool.py` | `ade0af585421f6be…` | ✅ | ✅ byte-equal |
| `tools/session.py` | `2019d45a46083935…` | ✅ | ✅ byte-equal |
| `main` | `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` | `2961a1f` ✅ | ✅ byte-equal |
| the rendered land message | `b6d896c6961d8b52` | ✅ | — |

**All three hold. The message digest moved with the message** — the banner carries
`b6d896c6961d8b52`, which is the sha256 prefix of the 4,800 bytes that exist, so the window's
`MSGDIGEST` guard will pass on these two files and refuse any other pair.

### R4 — THE MECHANICAL SCREENS, ALL RE-RUN

* **Identical integer sets — still true, and still proved as a set.** Every standalone integer in
  the banner appears in the land message and vice versa: **`0` in each direction.** The Cursor
  parenthetical adds `2026-09-08`, which is already in both (ruling 6's file name) and is not a
  bare integer.
* **Ten-digit ids — PASS.** No digit run of nine or more exists in the banner, in the land message
  or in the window.
* **The strip rule — PASS.** Same three benign kinds as round 1 and no others: the *instrument's*
  own refusals (findings), `door.yml` as a filename, and the one provenance attribution
  *"Not guarded, by the maker's own account"*. No sentence about a draft, a round, a door's
  refusal as process, or this coordinator.
* **The two retired claim strings — PASS, 0 hits.** Re-extracted from the `A40-RETIRED-CLAIM`
  sentinels in `main:packages/spine/tests/test_corpus.py`, counted without printing: **0** in the
  banner, the land message, both drafts and the window, on the four-string superset **and** on the
  two declared strings alone.
* **The suite, re-run because I had the clone open** — package applied, worker 881:
  `Ran 156 tests in 8.329s … OK`.

### CARRIED, UNCHANGED

The land message's subject line is **178 characters** (was 181) — the scripts door's **F-9**,
carried as *"PARTIAL by design — agreed"*, and not mine to reopen. *"this banner is appended"*
where the window inserts at the `## Now` anchor with `−0`; *"ruling 6 of 2026-09-08"* for a ruling
made in Round 5 on 2026-09-09 in a file of that name — both named in round 1, both unchanged, both
still not refusals. The three of the maker's seven uncovered shapes the banner does not carry (the
check-to-use race, Windows, the branch-blind refusal sentence) are unchanged and still fairly
omitted: none is an unguarded opening. **The two hedges of §9 stand exactly as written** — the
maker *"did not run them on a case-sensitive volume and I do not claim to have"* (the code door
built the volume instead), and *"THE BRANCH-BLIND REFUSAL SENTENCE, NOT CURED. I ACCEPT THE
DEFERRAL."* No artifact of this landing claims otherwise.

### ACCOUNTING — DELTA ROUND

* **Four cures asked for, four driven, four confirmed.** Both round-1 refusals are cured at their
  cause rather than at their wording: the Cursor sentence now cites the file the landing ships,
  and the history claim is deleted rather than softened. Both named items are cured, and the `İ`
  repair uses the code door's own distinction rather than an invention of mine.
* **New findings: none of any severity.** I looked for a new claim smuggled in by the repair — the
  Cursor parenthetical is the only new assertion in either artifact, and all five of its clauses
  drive.
* **Nothing regressed:** every number of round 1 re-derives (`GUARDCALLS` 11, `MAINSHA` `2961a1f`,
  `LANDDATE` today), the integer sets are still equal, the three bindings still hold, the strip
  rule and both string screens are still clean, and `156 tests … OK`.
* **The founder's checkout was READ-ONLY** — I ran nothing in it. Scratch removed. No `__pycache__`
  created under `build/`: the one pre-existing directory is unchanged. Never opened: `sheets/`,
  `exchange/founder-lane/`, `exchange/sealed-lane/`, anything named `DOSSIER`, `crucible/ANSWERS*`,
  any `.env`, `~/Work/Libration Docs`. No key, token or person-datum appears here — screened with
  the repository's own oracle, not a regex of mine (`spine.pii`, worker 881). No model call, no
  GitHub post, no network. This report is the one thing I wrote.

**The two sentences I refused are gone, and neither was replaced by a softer version of itself.
The banner now tells a reader of `fix_plan.md` that Cursor was driven, when, by whom, and where
the record is — in the same commit that ships that record — and it claims nothing about
`fix_plan.md`'s history at all. The four kinds of wall spelling are named by what each one
actually does. No universal survives in any of the three artifacts, headline included. Every
number re-derives, the three bindings bind, and the window and the fill are still the bytes the
scripts door signed. I have nothing left to refuse.**

BANNER SAFE
