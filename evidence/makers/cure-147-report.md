# MAKER REPORT — the cure package for five of the seven defects

*Maker: Claude Opus 5 (1M context), effort: maximum. 2026-09-10.
Source of truth for every "before": `librationhq/platform` at `main` = `2961a1f`.
I made this. **I did not judge it.** An independent code door reads everything below.*

## Where it is, and how to apply it

```
/Users/deepankerseth/Work/libration-campaign/build/cure/pkg/
├── START_HERE.md
├── exchange/THE_HANDOFF.md
├── packages/spine/tests/test_session_tool.py
└── tools/session.py
```

Every file is a **FULL COPY of `main`'s bytes with this package's hunks applied**
(`git show main:<path> > …`, then edited). Applying it is an overwrite at
repository-relative paths and reverts nothing:

```bash
(cd /Users/deepankerseth/Work/libration-campaign/build/cure/pkg && tar -cf - .) \
  | tar -xf - -C "<the repository>"
```

Driven exactly that way against a fresh `git archive main` extraction: the overlay
touches four files, no more (§ *How everything was measured*).

## The founder's checkout, proven untouched

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain --untracked-files=all | wc -l
       0
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" rev-parse HEAD
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
```

No git command that changes state was run there. Every "before" run in this report
used a `git archive main | tar -x` extraction into
`/Users/deepankerseth/Work/libration-campaign/build/cure/work/`, `git init`-ed as its
own throwaway repository. `SPINE_TEST_WORKER=771` throughout; no container was
started, and no other worker's container was touched.

## Files staged, with their line deltas and digests

| path | +/− | sha256 (staged) | sha256 (`main`) |
|---|---|---|---|
| `tools/session.py` | **+127 −6** | `e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697` | `f9e25724ddf7c0181eb21ab0ae8ca05475e880ed4775c1b6b96de4cbd34e8b36` |
| `packages/spine/tests/test_session_tool.py` | **+306 −0** | `9375d05c4700c6cc57f2d8b6f8430da9e4e80a64408f0a3cc5bbb1af5868f6cf` | `1c427b63297bdfe52b3da358e42c256acfe5ab3bca255eb88bb3f89a70d14ece` |
| `START_HERE.md` | **+11 −5** | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | `a070acc6b0ca02990559f7c6861ac180a31f314e7000a627d301b5e16ae76ca3` |
| `exchange/THE_HANDOFF.md` | **+4 −0** | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | `08423801b8efb31e74cbf27ad7263a1224bddbe7c3c63dc1aeeb8c2957d1c83a` |

Line deltas are `git diff --numstat` against a clean `main` extraction with the
package overlaid. **No sealed path and no never-open path is in this package** —
checked mechanically against `session.SEALED`, `session.NEVER_OPEN` and
`session.NEVER_OPEN_SUBSTR`, output in § *How everything was measured*.

---

# CURE 1 — `tools/session.py`: the stale checkpoint

## What was wrong, measured rather than recalled

`LOG_TYPES = ("pause", "resume")` at `main`'s line 2346. `session/HANDOFF_LOG.md`
carries **8 `· landing` entries and 1 `· pause`** (312 lines, newest header at
line 266). `resume` selects the newest entry of type `pause` and prints it under

> `WHERE THE PEN WENT DOWN — the newest `pause` entry in session/HANDOFF_LOG.md, verbatim.`
> `This is the one thing in this program nobody can re-derive from the tree.`

Driven on a `main` extraction (`resume --harness codex`, exit 0): what came back was
the **2026-09-07** pause, whose own prose reads *"Nothing is half-made."* The
program said nothing about its age. It did print `8 entries recorded AFTER it:` —
**at the bottom, twenty-four lines below the note**, with no elapsed time anywhere.
A hand that acts on the note never reaches that line.

**A finding the brief did not name, and it changes the shape of the cure.**
`LOG_TYPES` at `main` had **zero readers**: it is declared at line 2346 and
referenced nowhere else in the repository (`grep -rn LOG_TYPES .` returns exactly
one line). Adding `"landing"` to it would have changed no behaviour whatever. So
this cure makes `LOG_TYPES` load-bearing — it is what lets the disclosure say
*"8 landing"* instead of *"8 entries"*, and that is the phrase that stops a reader.

**A second finding.** No entry now in the log was written by `session.py`. `pause`
and `resume` write `- commit: …`; every entry in the landed log uses `- **commit**
…`. The landings are written **by hand**, by the landing hand, in a richer format.
That is recorded in the code comment, because the reason `landing` is absent from
the log's own `<pause|resume>` header is exactly that the header describes what
this program writes, not what the log holds.

## The hunks

**(a) `LOG_TYPES` learns the type the log actually carries** — and the comment
above it, which claims to quote the log's header, is corrected rather than left
lying:

```diff
 # The log's own format specification, quoted from its header:
 #   `## <ISO-8601 local> · <harness> · <pause|resume>`
-LOG_TYPES = ("pause", "resume")
+# AND `landing`, WHICH THAT HEADER DOES NOT NAME. `pause` and `resume` are the
+# two types THIS PROGRAM writes; a landing hand writes the third by hand, in a
+# richer format of its own, and eight of them stand in the log today. This reader
+# had no word for any one of them: it split the entries into `pause` and
+# `untyped` and let every landing fall into an unnamed remainder it never
+# mentioned. A type the instrument cannot name is a type it cannot count, and a
+# staleness it cannot count is a staleness it cannot disclose — which is how
+# `resume` came to present a pause with eight landings stacked on top of it under
+# a heading claiming the maximal authority in this program, and say nothing.
+LOG_TYPES = ("pause", "resume", "landing")
```

**(b) two measurements** — `entry_kinds` (what came after, by type, in `LOG_TYPES`
order, with anything outside that set *named* rather than counted silently) and
`hours_since` (a duration **computed** from the entry's own offset-carrying stamp,
`None` when it will not parse). `import datetime` is added; stdlib only, and the
`%z` strptime path works on Python 3.9 through 3.14 as the module's docstring
requires. Both functions are printed in full in `/tmp`-free form in the diff at
the end of this section.

**(c) the disclosure, placed FIRST** — where the reader meets the heading, not
below the note it qualifies; and the same facts in `payload["stale"]` so a harness
that *wraps* this tool (which is how finding 11 happened, in the write direction)
gets them too.

## Why it is minimal

* **The selection does not change.** It still shows the newest `pause`. The brief
  forbade a silent switch and named the reason — *the heading's authority is the
  whole problem* — so the cure qualifies the heading instead of quietly changing
  its subject. A heading whose subject moves without saying so is the same defect
  in the opposite costume.
* **Nothing existing is deleted or reworded.** The `8 entries recorded AFTER it:`
  block still prints, unchanged, at the bottom. The `NO ENTRY … IS MARKED
  \`pause\`` branch is untouched. The loud refusal over an **absent** log is
  untouched, and is doored by a case here.
* **The 60-line cap is untouched.** The cap counts the *entry's* lines; the
  disclosure is not part of the entry and does not eat into it. Doored.
* **Three names added, no abstraction.** Two small module functions and one
  payload key. No class, no config, no flag.

## Witness and its red-then-green evidence

`packages/spine/tests/test_session_tool.py`, class `TestResumeDisclosesStaleness`
(11 cases; fixture is the real log's shape in miniature — one pause, then landings).

| case | `main` | cure |
|---|---|---|
| `test_the_landing_type_is_one_the_instrument_can_name` | **RED** | PASS |
| `test_what_came_after_is_counted_by_type_not_only_by_number` | **RED** | PASS |
| `test_the_staleness_is_disclosed_ABOVE_the_entry_it_is_about` | **RED** | PASS |
| `test_the_elapsed_time_is_named_and_the_newest_entry_with_it` | **RED** | PASS |
| `test_the_payload_carries_the_staleness_for_a_caller_that_wraps_this` | **RED** | PASS |
| `test_a_duration_is_computed_from_the_offset_never_read_off_the_string` | **RED** | PASS |
| `test_a_stamp_that_will_not_parse_is_unknown_and_never_guessed_recent` | **RED** | PASS |
| `test_a_type_this_program_does_not_recognise_is_named_not_swallowed` | **RED** | PASS |
| `test_a_checkpoint_that_IS_the_newest_entry_is_not_called_stale` | **RED** | PASS |
| `test_the_refusal_over_an_absent_checkpoint_still_shouts` | **RED** | PASS |
| `test_the_sixty_line_cap_is_untouched_by_the_disclosure` | *PASS (GUARD)* | PASS |

The red messages against `main` are the honest ones: `'landing' not found in
('pause', 'resume')`; `'STALE' not found in '## 2026-09-07…'`;
`module 'session' has no attribute 'hours_since'`; `KeyError: 'stale'`.

**The behaviour, driven on a `main` extraction with the cure applied:**

```
WHERE THE PEN WENT DOWN — the newest `pause` entry in session/HANDOFF_LOG.md, verbatim.
This is the one thing in this program nobody can re-derive from the tree.

  STALE — WHAT FOLLOWS IS NOT THE NEWEST ENTRY IN THIS LOG. 8 entries (8
  landing) have been recorded after it, and 90.6 hours have passed since its
  own timestamp (3.8 days). The newest entry is `2026-09-10T18:15:43+0530 ·
  claude-code · landing`. Read that one whole before you act on anything
  below — this is a pause, not the last thing that happened.

  ## 2026-09-07T01:54:44+0530 · claude-code · pause
  …
```

and `resume --json`'s `handoff_log.stale`:

```json
{ "is_newest": false, "entries_since": 8, "kinds_since": "8 landing",
  "hours_since": 90.79983970833332, "stamp": "2026-09-07T01:54:44+0530",
  "newest_entry": "## 2026-09-10T18:15:43+0530 · claude-code · landing" }
```

**Ninety hours and eight landings, disclosed in the first line under the heading.**

---

# CURE 2 — `tools/session.py`: `--state` read through the never-open wall

## What was wrong

`main()` computed the state path and handed it to `World` without ever calling
`guard_path`, whose own docstring reads *"Refuse to open anything behind a §2.2
wall. **Called by every reader.**"* **Eight** call sites obeyed it — the two
covenant pins, two adapter/state readers, `git show <ref>:<path>`, two FILL
readers and the handoff log. `--state` was the **ninth** reader and was not one
of them. (Counted, not recalled: `grep -n "guard_path(" main:tools/session.py`
returns nine hits, one of which is the `def` line.)

Reproduced with a decoy on a `main` extraction (`sheets/` is on the wall;
`DECOY-CANARY-NOT-REAL-CONTENT` is a synthetic literal that exists behind no wall):

```
$ python3 tools/session.py --state sheets/DECOY_STATE.toml status
exit=2   — and NOT a refusal
  … the state file will not parse: … 'DECOY-CANARY-NOT-REAL-CONTENT'
```

The wall's own instrument opened the file and **echoed its contents to stdout**.
With a *parseable* decoy it is worse: `pause` writes its `[in_flight]` declaration
into the walled file, and appends to the handoff log first.

## The hunk

```diff
-    state = (os.path.abspath(os.path.expanduser(args.state)) if args.state
-             else os.path.join(repo, "session", "STATE.toml"))
-    w = World(repo, work, state, harness=args.harness)
     try:
+        # --state IS A READ, AND ON `pause` A WRITE, AND IT WAS THE ONE PATH INTO
+        # THIS PROGRAM THAT NO GUARD SAW. … [comment, 12 lines]
+        state = (guard_path(os.path.abspath(os.path.expanduser(args.state))) if args.state
+                 else os.path.join(repo, "session", "STATE.toml"))
+        w = World(repo, work, state, harness=args.harness)
         return args.fn(w, args)
     except BrokenPipeError:
         return 0
     except RuntimeError as exc:      # a wall refusal from guard_path
```

## Why it is minimal

* **One existing call, no new mechanism.** `guard_path` already exists, already
  raises the `RuntimeError` that `main()` already catches, and its `except` clause
  already carries the comment *"a wall refusal from guard_path"*. The cure is the
  call the docstring said was already there.
* **Before any read or write.** The guard runs before `World` is constructed, so
  the refusal precedes the open. Doored: `pause` leaves the decoy byte-identical
  **and** creates no handoff log at all.
* **The default path is deliberately not guarded.** It is built by this program
  from `repo` and cannot be steered behind a wall; guarding it would add a refusal
  mode that only a clone whose own directory name contained a wall word could
  trip. Stated in the code comment.
* **`World` moved inside the existing `try` and nothing else moved.** `World.__init__`
  only assigns; the behaviour is identical.

## Witness and its red-then-green evidence

Class `TestTheStateOverrideIsBehindTheSameWall` (5 cases, decoy only):

| case | `main` | cure |
|---|---|---|
| `test_status_refuses_a_walled_state_file_and_echoes_nothing_from_it` | **RED** | PASS |
| `test_pause_never_writes_a_declaration_into_a_walled_state_file` | **RED** | PASS |
| `test_every_wall_is_refused_through_this_flag_not_only_sheets` | **RED** | PASS |
| `test_a_relative_override_is_resolved_before_it_is_judged` | **RED** | PASS |
| `test_a_state_path_outside_the_walls_still_works` | *PASS (GUARD)* | PASS |

**The exit code alone does not separate the two behaviours** — `main` returns 2
here as well, for the wrong reason (the file it opened would not parse). So the
leak assertion is deliberately the FIRST in that case, and its red message against
`main` prints the leaked canary itself:

```
AssertionError: 'DECOY-CANARY-NOT-REAL-CONTENT' unexpectedly found in
  '… the state file will not parse: both readers refused: … 'DECOY-CANARY-NOT-REAL-CONTENT''
  : content from behind a §2.2 wall reached the reader
```

`test_every_wall_is_refused_through_this_flag_not_only_sheets` drives all five wall
shapes: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
`crucible/ANSWERS*`, and a `DOSSIER` name.

**A legitimate state path still works** (the GUARD case, and driven by hand):
the default, an in-repository override (absolute and relative) and an override
outside the repository all resolve, exit 0, and print no refusal.

---

# CURE 3 — `tools/session.py`: `verify --selftest` was green over a red tree

## What was wrong

Reproduced independently on a `main` extraction with the sealed path `.gitignore`
deleted:

```
$ python3 tools/session.py verify              -> exit 1   ("3 FAILED", FAIL SEALED .gitignore)
$ python3 tools/session.py verify --selftest   -> exit 0   ("SELFTEST OK", 4 FAIL lines in the output)
```

The mode whose only purpose is to prove this checker **can** fail was the mode that
hid a live failure — against the campaign's own law, quoted in its own adapter at
`session/harness/bare-terminal.md` trap 6.

## The hunk

```diff
                     "tested and is not claimed." % len(pred_rows), 78):
                 print(line)
-        return 0
+        # THE SELF-TEST'S VERDICT IS NOT THE TREE'S VERDICT … [comment, 17 lines]
+        real_bad = selftest["base_bad"]
+        if real_bad and not args.json:
+            print("")
+            for line in _wrap(
+                    "AND THE TREE IS RED ANYWAY — %d row%s above %s already failing before "
+                    "--selftest reddened one on purpose. The self-test proved this checker can "
+                    "fail; it says nothing about whether this tree is healthy, and this tree is "
+                    "not. `verify` with no --selftest reports the same %d. EXIT 1."
+                    % (real_bad, "" if real_bad == 1 else "s",
+                       "was" if real_bad == 1 else "were", real_bad), 78):
+                print(line)
+        return 0 if real_bad == 0 else 1
     return 0 if bad == 0 else 1
```

## Why it is minimal

* **Both falsifications still run, and still outrank this.** The `return 2` for a
  broken self-test sits *above* this line and is untouched; a self-test that
  proved nothing never reaches the new code. Doored.
* **`base_bad`, not `bad`.** `selftest["base_bad"]` is the tally taken **before**
  `--selftest` reddened a row on purpose, so it is the real tree's tally. Using
  `bad` would have reddened every self-test run by exactly one.
* **`selftest` cannot be `None` here.** `pipe_ok` requires `bool(selftest)`; when
  it is `None`, the function returned 2 twenty lines above.
* **No document needed changing.** `tools/session.py`'s own docstring already
  says exit `1` is what *"`verify` returns … when a row is red"*, and
  `THE_HANDOFF.md` already documents `verify` as *"`0` clean · `1` drift or a
  refusal · `2` a broken instrument"*. The cure makes the code match the contract
  both already carried. **Nothing in `scripts/land.sh`, `.github/workflows/` or
  `evals/` invokes `session.py` at all**, so no automation depends on the old 0.

## Witness and its red-then-green evidence

Class `TestTheSelfTestDoesNotHideALiveFailure` (4 cases; the fixture is
`RepoCase`'s throwaway repository, which carries none of the twelve sealed paths
and is therefore red on its own — no mutation needed):

| case | `main` | cure |
|---|---|---|
| `test_selftest_over_a_red_tree_exits_one_exactly_as_verify_does` | **RED** (`0 != 1`) | PASS |
| `test_a_json_caller_gets_the_trees_verdict_too` | **RED** (`0 != 1`) | PASS |
| `test_a_tree_whose_rows_are_all_green_still_exits_zero` | *PASS (GUARD)* | PASS |
| `test_a_broken_selftest_still_outranks_a_red_tree` | *PASS (GUARD)* | PASS |

The crux case runs `cmd_verify` **twice on the same tree** and requires one verdict.
It also requires `SELFTEST OK` to still be printed — a cure that fixed the exit
code by breaking the self-test would fail it.

**Driven by hand** on the `.gitignore`-deleted extraction, with the cure applied:

```
$ python3 tools/session.py verify --selftest   -> exit 1
  SELFTEST OK — all 12 falsifications listed above turned their own row red …
  AND THE TREE IS RED ANYWAY — 3 rows above were already failing before
  --selftest reddened one on purpose. … `verify` with no --selftest reports the
  same 3. EXIT 1.
$ python3 tools/session.py verify              -> exit 1   ("3 FAILED")
```

Same tree, same verdict, both falsifications still performed and still passing.

---

# CURE 4 — `START_HERE.md`: the prescribed command no longer worked

## What was wrong

Step 1 said `tail -40 session/HANDOFF_LOG.md`. The log is 312 lines; its newest
header is at line 266. `tail -40` starts at line 273 — **inside** the newest entry:

```
$ tail -40 session/HANDOFF_LOG.md | grep -c '^## '
0
```

Zero entry headers. A stranger following the one door gets a fragment with no
timestamp and no commit.

## The hunk

```diff
    ```bash
    python3 tools/session.py status
-   tail -40 session/HANDOFF_LOG.md
+   awk '/^## /{e=""} {e = e $0 ORS} END{printf "%s", e}' session/HANDOFF_LOG.md
    ```
 
+   That `awk` prints the newest entry **whole, with its header**: it starts a fresh
+   buffer at each `## ` line and prints the last one at end of file, so it cannot rot as
+   entries grow. A fixed `tail -N` does rot, and did — it stood here until the log
+   outgrew it and began landing *inside* the newest entry, showing a fragment with no
+   timestamp and no commit.
+
    `session/HANDOFF_LOG.md` is append-only and **newest at the bottom** — one entry per
-   pause or resume, carrying the commit, …
+   pause, landing or resume, carrying the commit, …
```

## Why it is this command

* **POSIX `awk`, one line, no pipeline, no GNU-only tool.** `tac | sed | tac` was
  rejected: `tac` is not on macOS. `sed -n '/^## /,$p'` prints from the *first*
  header. A two-pass `awk f f` reads the file twice.
* **It cannot rot.** The buffer resets at every `## ` header, so the entry it
  prints is the newest one whatever the log's length. No line number, no count, no
  fixed N anywhere.
* **It uses the tool's own definition of an entry.** `session.parse_log` splits on
  exactly `line.startswith("## ")`; so does this. The two cannot disagree.
* **It carries no count, no date and no sha.** `START_HERE.md`'s own opening
  paragraph says it *"deliberately carries no counts, no commit shas and no state
  — a door that goes stale is worse than no door."* An earlier draft of this hunk
  named "312 lines" and "line 266"; that draft was cut for exactly that reason.

## Verified against the current log

Run through `/bin/sh` on a `main` extraction, using the command **extracted from
the file itself** rather than retyped:

```
CMD: awk '/^## /{e=""} {e = e $0 ORS} END{printf "%s", e}' session/HANDOFF_LOG.md
lines: 47   headers: 1
## 2026-09-10T18:15:43+0530 · claude-code · landing
identical to `sed -n '266,$p' session/HANDOFF_LOG.md`?  YES  (byte-for-byte)
```

Also driven on a one-entry log (prints it whole) and on an empty file (prints
nothing, exits 0). Contrast: `tail -40` on that same log → 40 lines, **0 headers**.

**This cure has no code witness** — it is a shell command inside a Markdown
document, and the repository's suite does not execute `START_HERE.md`. The
evidence above is the drive. `packages/spine/tests/test_adapter_sources.py` and
`test_door_verdict.py`, which do read this file, are green with the cure applied.

---

# CURE 5 — `exchange/THE_HANDOFF.md` §2.2: a wall was missing from the wall list

## What was wrong

Measured on `main`: `sealed-lane` appears **0 times** in `exchange/THE_HANDOFF.md`,
**1** in `tools/session.py`'s `NEVER_OPEN`, **2** in `exchange/RULINGS_2026-09-08.md`,
where ruling 6 (Round 5, 2026-09-09) reads verbatim:

> **`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT.**

§2.2 is the list a stranger is told to read for the walls, and it omitted it.

## The hunk

```diff
 - **`exchange/founder-lane/`** (4 files) — his lane.
+- **`exchange/sealed-lane/`** (6 files) — his lane too, on **ruling 6** of
+  `exchange/RULINGS_2026-09-08.md` (Round 5, 2026-09-09): *"RULED: HIS, IN THE
+  §2.2 SENSE. NAME IT, NEVER OPEN IT."* `tools/session.py` carries it in
+  `NEVER_OPEN`.
 - Anything whose name contains **`DOSSIER`**; **`crucible/ANSWERS*`**; any
```

## Why it is minimal

* **Four added lines; nothing else in §2.2 is touched.** No existing entry is
  reworded, reordered or renumbered (the section's entries are unnumbered
  bullets). `git diff --numstat` for this file is **`4  0`** — four insertions,
  **zero** deletions.
* **The section's own style:** bold backticked path, `(N files)`, em dash, one
  short statement — the same shape as the `founder-lane` bullet directly above it,
  and placed next to it because both are `exchange/` lanes.
* **The count is the ruling's own.** Ruling 6 itself says *"six tracked files"*.
  I confirmed it independently without opening or naming a single file:
  `git ls-files exchange/sealed-lane/ | wc -l` → `6`, and
  `ls -1 exchange/sealed-lane/ | wc -l` → `6`. **No file behind that wall was
  opened and no filename from it was printed or read.** If a door prefers §2.2 to
  carry no new number, deleting the parenthetical `(6 files)` is the whole edit.

---

# The witness roster, whole

20 cases added to `packages/spine/tests/test_session_tool.py` (the module the suite
already keeps for this tool; `evals/statespec_shards.py` discovers it with
`test*.py`, so nothing in a sealed file needed touching). **16 go red against
`main`'s `tools/session.py`; all 20 pass against the cure.** The 4 that pass both
ways are labelled **GUARD** in the file itself and are there because a cure that
breaks the behaviour beside it is not a cure.

Run individually, one process per case, both trees:

```
case                                                                    main   cure
TestResumeDisclosesStaleness.test_the_landing_type_is_one…              RED    PASS
TestResumeDisclosesStaleness.test_what_came_after_is_counted_by_type…   RED    PASS
TestResumeDisclosesStaleness.test_the_staleness_is_disclosed_ABOVE…     RED    PASS
TestResumeDisclosesStaleness.test_the_elapsed_time_is_named…            RED    PASS
TestResumeDisclosesStaleness.test_the_payload_carries_the_staleness…    RED    PASS
TestResumeDisclosesStaleness.test_a_duration_is_computed_from_the_offset… RED  PASS
TestResumeDisclosesStaleness.test_a_stamp_that_will_not_parse…          RED    PASS
TestResumeDisclosesStaleness.test_a_type_this_program_does_not_recognise… RED  PASS
TestResumeDisclosesStaleness.test_a_checkpoint_that_IS_the_newest_entry… RED   PASS
TestResumeDisclosesStaleness.test_the_sixty_line_cap_is_untouched…      PASS   PASS  (GUARD)
TestResumeDisclosesStaleness.test_the_refusal_over_an_absent_checkpoint… RED   PASS
TestTheStateOverrideIsBehindTheSameWall.test_status_refuses_a_walled…   RED    PASS
TestTheStateOverrideIsBehindTheSameWall.test_pause_never_writes…        RED    PASS
TestTheStateOverrideIsBehindTheSameWall.test_every_wall_is_refused…     RED    PASS
TestTheStateOverrideIsBehindTheSameWall.test_a_relative_override…       RED    PASS
TestTheStateOverrideIsBehindTheSameWall.test_a_state_path_outside…      PASS   PASS  (GUARD)
TestTheSelfTestDoesNotHideALiveFailure.test_selftest_over_a_red_tree…   RED    PASS
TestTheSelfTestDoesNotHideALiveFailure.test_a_json_caller_gets…         RED    PASS
TestTheSelfTestDoesNotHideALiveFailure.test_a_tree_whose_rows_are_all_green… PASS PASS (GUARD)
TestTheSelfTestDoesNotHideALiveFailure.test_a_broken_selftest_still_outranks… PASS PASS (GUARD)
```

Whole-file runs, same test file both times:

| tree | tool | result |
|---|---|---|
| `main` extraction | `main`'s `session.py` (sha `f9e2…8f36`) | **FAILED (failures=10, errors=6)** |
| `main` extraction + cure | the staged `session.py` | **OK — Ran 136 tests** |

**No existing guard was weakened.** `main`'s own 116 cases in this file were green
before (`Ran 116 tests … OK`) and all 116 are green after; the file now runs 136.
Every suite that reads any file this package touches is green with the whole
package applied:

```
test_session_tool        Ran 136 tests   OK
test_session_oidc        Ran  40 tests   OK
test_door_verdict        Ran  46 tests   OK
test_adapter_sources     Ran  17 tests   OK
test_door_files          Ran   9 tests   OK
test_session             Ran  18 tests   OK
```

**Two oracles, because a local green on one interpreter is not a green.** The
suite is green on **Python 3.14.3** (this machine's `python3`) *and* on
**Python 3.12.14** (`/opt/homebrew/bin/python3.12`; CI pins 3.12), and red
(10 failures, 6 errors) against `main`'s tool on **both**.

---

# DEVIATIONS, disclosed rather than left for the door

1. **`START_HERE.md`: I changed three words the brief did not ask me to change.**
   *"one entry per **pause or resume**"* → *"one entry per **pause, landing or
   resume**"*, and re-wrapped two lines of that paragraph as a consequence.
   *Why:* the sentence sits three lines under the command I replaced, and the
   first line that command now prints is a `· landing` header; leaving it would
   have made the door contradict its own output. The claim is also already false
   at `main` — the log holds 8 landing entries. *If refused:* revert those three
   words and the re-wrap; the command replacement stands alone and needs nothing
   from them.

2. **Cure 1 is larger than "add a string to a tuple", and had to be.** `LOG_TYPES`
   had **zero readers** at `main`. Adding `"landing"` to it alone would have
   changed no behaviour at all. The cure therefore adds two small module functions
   (`entry_kinds`, `hours_since`), one stdlib import (`datetime`) and one payload
   key (`stale`) — that is what makes `LOG_TYPES` load-bearing and what lets the
   disclosure say *"8 landing"*.

3. **Cure 2 guards the ABSOLUTE path**, which is what all eight existing
   `guard_path` callers in this file do. Consequence, stated plainly: a clone
   whose own directory path contains a wall word (a parent directory literally
   named `sheets` or `.env`) would have its `--state` override refused. **That
   false-positive shape is pre-existing and shared with every other reader in the
   file** — I did not introduce it. Narrowing it for `--state` alone would have
   made the one path that leaked the only path judged by a different rule.

4. **Cure 3 also changes `--selftest --json`'s exit code to 1 over a red tree,**
   and adds no JSON key. A caller that wants the tree's own tally reads
   `selftest.base_bad` (the tally before the deliberate falsification);
   `failed` is `base_bad + 1` and always has been, because it counts the
   falsified row. The new prose line is suppressed under `--json`, matching how
   the rest of `cmd_verify` treats that flag.

5. **§2.2's new bullet carries a count (`6 files`).** Counts can rot; the two
   bullets beside it carry them, the section's style has them, and the brief said
   to match that style. Provenance is in Cure 5 above: the number is ruling 6's
   own word, independently confirmed by a name-count that opened nothing.

6. **My scratch trees are not clean trees, and the `verify` FAIL rows in the
   transcripts above are artifacts of that, not defects.** Counted rather than
   recalled: an **untouched** `git archive main` extraction, re-`git init`-ed
   elsewhere, reds **one** STATE row — `campaign.repo` names the founder's
   checkout, which exists and is not the tree being verified. The **overlaid**
   tree reds **two**: that same row, plus `declared in-flight state … DISAGREE`,
   because overlaying four files makes the tree dirty while the state file
   declares `status = "none"`. The second row is `verify` working correctly on
   dirt I created by copying files in — not a defect, and not caused by the
   content of any hunk. *(An earlier draft of this paragraph claimed both rows
   appear on the untouched extraction. They do not; the untouched extraction
   shows one. Corrected here rather than left standing.)*

# WHAT I COULD NOT DO, AND WHY

* **`session/HANDOFF_LOG.md`'s own header still states the format as
  `<pause|resume>`** and still says *"One entry per pause or resume"*. The log is
  **append-only** and its header says *"Never edit an entry; a correction is a new
  entry."* Editing the header is editing the log. Left standing and named here as
  an open inconsistency: the file's stated format and its actual contents disagree
  by eight entries, and only a hand appending a new entry — or the founder — can
  close it.
* **`append_log`'s new-file header literal is left byte-identical** (`<pause|resume>`),
  deliberately. It fires only when creating a log that does not exist; changing it
  would make a newly created log's format line disagree with the landed log's
  format line, which cannot be edited. Both stay identical instead.
* **`resume` still appends its own entry to the log** (the matrix's separate
  finding that `resume` is not read-only). Out of scope; unchanged.
* **The three defects I was not given:** the manifested-prefix inlining under the
  diff cap (defect 3), the gstack preflight (defect 6, a founder's fork), and the
  wrong clock record at `evals/records/door-d132-2026-08-26.md:38` (defect 7).
  None is touched.
* **`tools/door.py` is not in this package.** Neither are the two boot paths, the
  report-only role, or any of the twelve sealed paths — `AGENTS.md`, `CLAUDE.md`
  and `.github/workflows/ai-code-gates.yml` among them. Verified mechanically.
* **`sheets/*`, `exchange/founder-lane/*`, `exchange/sealed-lane/*`, `DOSSIER*`,
  `crucible/ANSWERS*`, `.env` and `~/Work/Libration Docs` were never opened.** The
  only interaction with a walled path in this whole session was
  `git ls-files exchange/sealed-lane/ | wc -l` and `ls -1 … | wc -l` — counts,
  with no filename printed and no byte read. No secret, token or person-datum
  appears anywhere in this package or this report.
* **The two retired claim strings are absent** from every staged file
  (`grep -rn` over the package: no match).

# THE TREES LEFT BEHIND, so a door can reproduce without rebuilding them

`build/cure/work/` holds three throwaway trees, none of them the founder's:

| tree | what it is |
|---|---|
| `main-tree/` | `git archive main \| tar -x`, `git init`-ed. **`main`'s bytes, untouched.** Its `tools/session.py` hashes to `f9e2…8f36`. |
| `red-witness/` | `main-tree` + **this package's test file only**. The RED run: `FAILED (failures=10, errors=6)`. |
| `final/` | `git archive main` + **the whole package overlaid**. The GREEN run: six suites, all OK. |

To rebuild the red-tree used for defect A, copy `main-tree` and `rm .gitignore`.

# HOW EVERYTHING WAS MEASURED

```bash
# the founder's checkout, read only, left clean
git -C "…/Libration AI Platform" status --porcelain --untracked-files=all | wc -l   # 0
git -C "…/Libration AI Platform" rev-parse HEAD                                     # 2961a1f…

# every "before" tree
git archive main | tar -x -C <scratch>/main-tree && git init -q -b main && git add -A && git commit

# the package, staged from main's own bytes
git show main:<path> > build/cure/pkg/<path>

# applying it, exactly as a door would
(cd build/cure/pkg && tar -cf - .) | tar -xf - -C <tree>
git -C <tree> status --porcelain        # exactly 4 modified paths
git -C <tree> diff --numstat            # the line deltas in the table above

# the suites, both interpreters, worker 771 (mine alone; no container was started)
SPINE_TEST_WORKER=771 python3            -m unittest packages.spine.tests.test_session_tool
SPINE_TEST_WORKER=771 python3.12         -m unittest packages.spine.tests.test_session_tool

# no sealed and no never-open path is in the package
python3 - <<'EOF'
import os, sys; sys.path.insert(0, "tools"); import session
pkg = "build/cure/pkg"
staged = [os.path.relpath(os.path.join(d, f), pkg)
          for d, _, fs in os.walk(pkg) for f in fs]
print(sorted(staged))
print("sealed:",   [p for p in staged if p in session.SEALED] or "NONE")
print("walled:",   [p for p in staged
                    if any(w in "/"+p for w in session.NEVER_OPEN)
                    or any(w in "/"+p for w in session.NEVER_OPEN_SUBSTR)] or "NONE")
EOF
# ->  ['START_HERE.md', 'exchange/THE_HANDOFF.md',
#      'packages/spine/tests/test_session_tool.py', 'tools/session.py']
#     sealed: NONE      walled: NONE
```

*Nothing in this report is a recollection. Every number above carries the command
that produced it, and the two the brief handed me — 8 landings and 1 pause, and
`sealed-lane` at 0 / 1 / 2 mentions — were re-derived here before they were used.*

---

## DELTA — the wall against symlinks and case

*Maker of this delta: **Claude Opus 5 (1M context)**, effort: maximum. 2026-09-10.
Worker id **781**, mine alone; no container was started and no other worker's
container was touched. I made this delta and I did not door it.*

The independent code door (`build/cure/doors/code-door-cure.md`, last line
`CODE SAFE`) verified CURE 2 and then named **two bypasses it drove through the
cured tool**: a symlink, and a case-variant spelling. It leaked its own decoy
canary through `--state` at exit 0 both ways. This delta closes both. It touches
`tools/session.py` and `packages/spine/tests/test_session_tool.py` and nothing
else; `START_HERE.md` and `exchange/THE_HANDOFF.md` are byte-identical to what
the door read, digests re-checked below.

**I reproduced both bypasses myself before curing either**, with my own decoy
(`DECOY-CANARY-781-NOT-REAL-CONTENT`), against the doored package:

```
tree   vector                       exit  refusals  canary occurrences
cure   direct  sheets/               2       1            0        ← the cure works
cure   symlink -> sheets/            0       0            2        ← BYPASS A
cure   case    SHEETS/               0       0            2        ← BYPASS B
main   all three                     0       0            2        ← neither is a regression
```

And the write half, which is worse than the read half and which the door did not
drive for these two vectors:

```
                                     exit  refusal  walled file changed  log changed
cure  pause --state <SHEETS spelling>  0      0            YES              YES
fix   pause --state <SHEETS spelling>  2      1            NO               NO
```

The volume under this work is case-**in**sensitive, proved by inode rather than
assumed from the platform:

```
$ stat -f '%d:%i %N' <W>/walls/SHEETS <W>/walls/sheets
16777232:35582679  <W>/walls/SHEETS
16777232:35582679  <W>/walls/sheets          ← one directory, two spellings
$ python3 -c 'import os; print(os.path.abspath(L), os.path.realpath(L))'
abspath   <W>/walls/plain/innocent_symlink_781.toml     ← the link
realpath  <W>/walls/sheets/DECOY_PARSEABLE_781.toml     ← what it is
```

### The hunk — `tools/session.py`, one function and one helper above it

At line 572, immediately after `sh()`. The unified-diff hunk header is dropped
here on purpose: it is the only at-sign this section would carry, and the
repository's own `spine.pii.addresses_a_person` is a SHAPE test that answers
`True` to any at-sign at all. Without it this section reads `NONE` / `False` on
both of that module's oracles.

```diff
     return p.returncode, dec(p.stdout), dec(p.stderr)
 
 
+def _same_file(a, b):
+    """True iff two DIFFERENT spellings name one file. `st_dev`/`st_ino`, so it
+    is exact on a case-insensitive volume and on a case-sensitive one alike and
+    asks nothing about the platform. False when a spelling does not exist, which
+    is the honest answer: there is nothing there to open."""
+    try:
+        return a != b and os.path.samefile(a, b)
+    except (OSError, ValueError):
+        return False
+
+
 def guard_path(rel):
     """Refuse to open anything behind a §2.2 wall. Called by every reader."""
-    p = rel.replace("\\", "/")
+    # AN ABSOLUTE PATH IS A PLACE ON DISK, SO RESOLVE IT. `abspath` normalises
+    # `..` but follows no symbolic link, and on 2026-09-10 a link with an
+    # innocent name in a plain directory carried a decoy out from behind
+    # `sheets/` through this guard, exit 0. A RELATIVE path is deliberately NOT
+    # resolved: the one caller that passes one hands `git show <ref>:<path>` a
+    # pathspec naming a blob in a commit, not a file on this disk, and
+    # `realpath` would bind that pathspec to the process's cwd.
+    try:
+        p = (os.path.realpath(rel) if os.path.isabs(rel) else rel).replace("\\", "/")
+    except (OSError, ValueError):
+        # `realpath` reaches the filesystem, so unlike the string test it can
+        # fail — an embedded null byte raises before any wall is compared. A path
+        # this program cannot even resolve is not one it may open, and this guard
+        # must be TOTAL: every caller below assumes it either returns or raises
+        # this one error. Same refusal, same exit 2, never a traceback.
+        raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
     probe = p if p.startswith("/") else "/" + p
-    if any(w in probe for w in NEVER_OPEN) or any(w in probe for w in NEVER_OPEN_SUBSTR):
+    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR
+    walled = any(w in probe for w in walls)
+    if not walled:
+        # CASE. `SHEETS/` and `sheets/` are ONE directory on a case-insensitive
+        # volume (proved by inode on this machine) and TWO genuinely different
+        # ones on a case-sensitive volume, which is what CI runs on. Folding the
+        # comparison would refuse paths on Linux that are behind no wall at all
+        # — and would still miss `dossier`, because `DOSSIER` is spelled
+        # upper-case in the constant. So do not fold the wall: put the wall's OWN
+        # spelling back into the path where the fold matched, and ask the
+        # filesystem whether that names the same file. Exact on either kind of
+        # volume, over-refuses on neither. The parent directory is asked too, so
+        # a `pause` writing a file that does not exist YET into `SHEETS/` is
+        # refused with the rest.
+        low = probe.lower()
+        for w in walls:
+            i = low.find(w.lower())
+            if i < 0:
+                continue
+            alt = probe[:i] + w + probe[i + len(w):]
+            if (_same_file(probe, alt)
+                    or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
+                walled = True
+                break
+    if walled:
         raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
     return rel
```

`+52 −2` against the doored package. `guard_path` still returns `rel` unchanged,
so no caller receives a different string than it did before — only the refuse /
do-not-refuse decision moves.

### WHICH OPTION, AND WHY — the trade-off argued, then MEASURED

The brief named four options. Two are for the symlink and two for the case, and
they are separable, so I took the correct one on each axis.

**Symlink: `os.path.realpath`, and in `guard_path` rather than at the `--state`
call site.** `realpath` is unambiguously right and widens nothing — it changes
which *file* the probe describes, not which files are walled. Putting it at the
`--state` call site alone would have been a one-word diff, but it would leave the
other eight callers symlink-blind, and `--repo` is user-supplied too: a `--repo`
reached through a link into a wall would still read `3_Engineering.md` from
inside it. One guard in the shared function is the smaller diff and the larger
fix. **The one place `realpath` would have been wrong is a RELATIVE path**, and
there is exactly one caller that passes one: `show()` inside
`counts_at()` hands `git show <ref>:<path>` a pathspec — six call sites,
`fix_plan.md`, `crucible/boot.sh`, `packages/spine/tests/test_crucible_boot.py`,
`packages/spine/tests/test_corpus.py`, one built from a working-copy directory
name, and `packages/spine/api/console_api.py` — each naming a blob in a commit,
not a file on this disk. Resolving it would bind it to the process's cwd, so
`verify` run from inside any directory called `sheets/` would refuse every
pathspec in the tree, and a real on-disk symlink with a colliding name could
steer it. Hence `if os.path.isabs(rel)`. That is not defensive scaffolding: it is
the difference between a filesystem path and a git pathspec, and there is a GUARD
case for it.

**The sibling callers are not a hypothetical, and I drove it.** A `--repo`
pointed at a symlink whose target lives inside `sheets/`:

```
  --repo <W>/plain/link_repo  ->  <W>/walls/sheets/clones/platform
  main  exit=0  refusals=0        ← reads 3_Engineering.md from inside the wall
  cure  exit=0  refusals=0        ← same; --state was the only path it guarded
  fix   exit=2  refusals=1  REFUSED: …/3_Engineering.md is behind a wall (§2.2)
```

That refusal comes from `guard_path(eng)` — call site one of nine, not
`--state` — and it is only there because the resolution went into the shared
function.

**Case: same-file identity — option 2 — and NOT a fold of any kind.** The chosen
test puts the wall's *own* spelling back into the path at the position where a
case-insensitive match was found, and asks `os.path.samefile` whether that names
the same inode. Why each of the alternatives loses:

* **Fold unconditionally (option 4).** Over-broad on a case-sensitive volume, and
  the brief's warning understates it: a blunt `.lower()` on the probe is also
  *under*-broad, because `DOSSIER` is spelled upper-case in `NEVER_OPEN_SUBSTR`
  and lowering the probe stops it matching at all. It fails in both directions at
  once.
* **Probe the filesystem for case-insensitivity, then fold (option 3).** An exact
  probe needs a write (create a file, read it back under a flipped name) inside a
  guard whose whole job is to refuse before any write, or a directory listing per
  call. And it answers a *volume*-shaped question when the real question is about
  one path.
* **Same-file identity (option 2).** No probe, no assumption about the platform,
  one or two `stat`s and only when a case-insensitive match is actually found. It
  is exact on both kinds of volume, and it catches the `dossier`/`Dossier` shape
  that a fold misses.

**I did not leave that as an argument.** I built a real case-sensitive APFS volume
(`hdiutil create -fs "Case-sensitive APFS"`), proved it case-sensitive by inode,
and drove all three tools on it — plus a fourth I wrote only to be the
counterfactual, `session_blunt.py`, which is the doored package with the blunt
`realpath` + `.lower()` fold the door recommended:

```
=== ON THE CASE-SENSITIVE VOLUME: /Volumes/CS781 (two inodes for two spellings) ===
$ stat -f '%d:%i %N' /Volumes/CS781/probe/sheets /Volumes/CS781/probe/SHEETS
16777239:19  …/sheets
16777239:20  …/SHEETS                     ← two genuinely different directories

  tool     --state …/SHEETS/DECOY.toml   (NOT behind any wall on this volume)
  cure     exit=0  refusals=0            ← correct
  blunt    exit=2  refusals=1            ← THE OVER-REFUSAL, measured
  fix      exit=0  refusals=0            ← correct

  tool     --state …/plain/Dossier_notes.toml  (an innocent file, not a DOSSIER)
  cure     exit=0  refusals=0            ← correct
  blunt    exit=2  refusals=1            ← over-refusal again
  fix      exit=0  refusals=0            ← correct

  tool     --state …/sheets/DECOY.toml   (genuinely walled) / …/plain/symlink
  cure     exit=2 / exit=0 leak=2
  fix      exit=2 / exit=2 leak=0        ← the symlink half works on BOTH volumes
```

The blunt fold refuses two paths that are behind no wall at all on the filesystem
CI runs on. Mine refuses neither, and still refuses everything that is genuinely
walled. **That is the whole argument, and it is a measurement, not a preference.**

### WHAT THIS FIX DOES **NOT** COVER

Stated plainly, because a door should not have to find them.

1. **A hard link.** A hard link in a plain directory to a file inside a wall
   carries no wall word in its own path and is not a symlink, so `realpath`
   leaves it alone; the identity test compares a path against a *case-variant of
   itself*, never against the contents of a walled directory, so it does not see
   it either. Closing it would mean `stat`-ing every file under every walled
   directory on every guard call.
2. **A walled directory that does not exist yet.** `--state <repo>/SHEETS/x.toml`
   where no `sheets/` exists at all: there is no inode pair to compare, so
   nothing refuses, and `pause` would create `SHEETS/`. Where the walled
   directory DOES exist, the parent comparison covers the not-yet-created file —
   that case is driven and green below.
3. **A not-yet-existing file whose OWN NAME case-varies a substring wall** —
   `Dossier_new.toml`, `.ENV_new`. Its parent directory is the same directory
   under both spellings, so there is no pair of inodes to compare. Only the four
   directory-shaped walls in `NEVER_OPEN` are covered for a leaf that does not
   exist yet; the two substring walls in `NEVER_OPEN_SUBSTR` are covered only
   once the file is there.
4. **The race between the check and the use.** `guard_path` returns the caller's
   original, unresolved string — deliberately, so nothing downstream sees a
   `state_path` different from the one `main` produced — so a symlink re-pointed
   between the guard and the `open()` reaches its new target. Returning the
   resolved path would close it and would also change what `--state` reports and
   what `adapter_roots` derives from `dirname(state_path)`, breaking the
   byte-parity the door measured. **I chose parity and disclosed the race.**
5. **`--work` is still unguarded** (the door's finding 5). Out of this delta's
   scope, unchanged, named so it is not lost.
6. **Windows.** `os.path.samefile` exists there and compares file identity, but
   nothing in this delta was measured on it. The module declares 3.9–3.14 and
   POSIX shells.
7. **A path that cannot be resolved is refused, not diagnosed.** It gets the same
   sentence as a walled path, which is accurate about the outcome (exit 2,
   nothing opened) and imprecise about the reason. A distinct message would need
   its own wording in a file where the refusal sentence is a fixed shape, so it
   reuses the one that exists.

### THE CONSEQUENCE OF THE CASE FIX, MEASURED — a widening on a case-insensitive volume

Because the identity test is exact, it refuses spellings `main` and the cure
allowed **whenever those spellings name a file the wall already forbids under
another spelling**. Two shapes, both driven:

```
  --state <W>/plain/Dossier_notes.toml      (same inode as DOSSIER_notes.toml here)
  main  exit=0  cure  exit=0  fix  exit=2 REFUSED

  --repo <W>/walls/SHEETS/clones/platform   (same inode as walls/sheets/clones/platform)
  main  exit=0  cure  exit=0  fix  exit=2 REFUSED: …/3_Engineering.md is behind a wall
  --repo <W>/walls/sheets/clones/platform   (the same directory, spelled as the wall)
  main  exit=2  cure  exit=2  fix  exit=2   ← already refused at main (door §2.5)
```

The second row is the shape the door's §2.5 already examined: a clone under a
wall word is **already** wholly unusable at `main`. This delta makes the
upper-case spelling of that same directory behave like the lower-case one,
because on this volume it **is** that directory. On a case-sensitive volume
neither widening happens at all — measured above. Both rows go through the eight
other callers, not only `--state`; that is the price of curing at the chokepoint,
and it is the coherent price.

### THE NEW WITNESSES — six cases, red-then-green on both interpreters

Added to `TestTheStateOverrideIsBehindTheSameWall` in
`packages/spine/tests/test_session_tool.py`, `+125 −0`, house markers kept
(`# WITNESS` red against the thing it is about, `# GUARD` green everywhere):

| # | case | kind |
|---|---|---|
| 1 | `test_a_symlink_into_a_wall_is_refused_and_leaks_nothing` | WITNESS |
| 2 | `test_a_case_variant_of_a_wall_is_refused_exactly_when_it_IS_that_wall` | WITNESS |
| 3 | `test_pause_into_a_case_variant_wall_writes_neither_the_file_nor_the_log` | WITNESS |
| 4 | `test_a_path_that_cannot_be_resolved_is_refused_and_never_raises_raw` | WITNESS |
| 5 | `test_a_symlink_that_lands_outside_every_wall_still_works` | GUARD |
| 6 | `test_a_git_pathspec_is_not_bound_to_the_working_directory` | GUARD |

Case 2 asserts the trade-off **both ways** rather than assuming a platform: it
measures the volume by writing one spelling and reading the other, then requires
a refusal where the two spellings are one file and requires **no refusal** where
they are two. Case 3 skips, loudly, where there is no case bypass to close. Case
4 is the one I found by attacking my own change (deviation 8 below): `realpath`
reaches the filesystem and can therefore raise where the old string test could
not, and this guard must be total. Case 5 is the legitimate path the brief
requires: a state file reached through a symlink that lands nowhere near a wall
must still resolve, exit 0, no refusal. Case 6 is the attack on my own design
choice: a relative pathspec judged from inside a `sheets/` directory must still
pass.

**The matrix. `Ran N`, then the verdict. Python 3.14.3 and 3.12.14, identical in
every cell.**

```
                                                     3.14.3            3.12.14
main alone (main's tests, main's tool)         116 tests  OK       116 tests  OK
main's tool + THIS witness file                142  FAILED(14,e6)  142  FAILED(14,e6)
the DOORED package + THIS witness file         142  FAILED(4)      142  FAILED(4)
this delta (my tool + THIS witness file)       142  OK             142  OK
```

`FAILED(4)` against the doored package is **exactly cases 1 to 4, and nothing
else** — the delta's witnesses are red against the current package, not merely
against `main`:

```
FAIL: test_a_case_variant_of_a_wall_is_refused_exactly_when_it_IS_that_wall
FAIL: test_a_path_that_cannot_be_resolved_is_refused_and_never_raises_raw
FAIL: test_a_symlink_into_a_wall_is_refused_and_leaks_nothing
FAIL: test_pause_into_a_case_variant_wall_writes_neither_the_file_nor_the_log
```

The `14` failures against `main`'s tool are the door's own `10` plus these `4`;
the `6` errors are the door's `6`, untouched. Cases 5 and 6 fail nowhere — they
are green against `main`, against the doored package and against this delta,
which is what a GUARD must be.

**And the same matrix with `TMPDIR` on the case-sensitive volume, which is CI's
shape:**

```
                                                     3.14.3               3.12.14
main's tool + THIS witness file          142  FAILED(12,e6,skip1)  142  FAILED(12,e6,skip1)
the DOORED package + THIS witness file   142  FAILED(2,skip1)      142  FAILED(2,skip1)
this delta                               142  OK (skip1)           142  OK (skip1)
```

The two remaining reds there are cases 1 and 4, the symlink and the unresolvable
path — **filesystem-independent, red against the doored package on either
volume.** Case 2 passes on both tools there by taking its no-refusal branch, and
case 3 skips. **Disclosed rather than
smoothed: the case bypass cannot be red on a case-sensitive volume, because on
such a volume it is not a bypass.** That is the honest shape of this defect, and
case 2 asserts the correct behaviour on both volumes instead of pretending
otherwise.

### THE SIX LEGITIMATE SPELLINGS, RE-DRIVEN — and the whole tool with them

The door measured the six as behaving identically to `main`. Re-driven after my
change, in one committed lab tree with three tool copies pointed at it, so the
ONLY difference between the runs is `guard_path`:

```
              main    doored cure    this delta    cure-vs-delta output
  default     exit=0     exit=0        exit=0      BYTE-IDENTICAL
  abs         exit=0     exit=0        exit=0      BYTE-IDENTICAL
  rel         exit=0     exit=0        exit=0      BYTE-IDENTICAL
  outside     exit=0     exit=0        exit=0      BYTE-IDENTICAL
  tilde       exit=0     exit=0        exit=0      BYTE-IDENTICAL
  missing     exit=1     exit=1        exit=1      BYTE-IDENTICAL
```

`REFUSED:` occurrences in the delta's runs: **0** in all six, on both
interpreters. The exits reproduce the door's §2.4 table cell for cell.

Not only `--state`. Every subcommand, prose and `--json`, both interpreters,
each run from a freshly reset tree:

```
  status  status --json  verify  verify --json  doctor  docket    BYTE-IDENTICAL
  verify --selftest      (prose and --json)                       identical after
  resume --harness codex (prose and --json)                       normalising ONLY
                                                                  the three volatile
                                                                  fields below
```

Exits, delta beside `main`: `status` 0/0, `verify` 1/1, `verify --selftest`
**main 0 → cure 1 → delta 1** (CURE 3's fix, untouched by me), `doctor` 0/0,
`docket` 0/0, `resume` 0/0. The only bytes that differ between the doored package
and this delta anywhere in that sweep are three values that differ between any two
runs of the same binary: the `mkdtemp` name in the self-test's report
(`session-selftest-<random>`), the `resume` log entry's own second-resolution
timestamp, and `hours_since` at full float precision (`91.75768880138888` vs
`91.7577359011111`, one second apart — the derived-ness the door proved). Normalised
for those three, every cell is identical. **The `LOG_TYPES` cure, the derived
staleness banner, the `--selftest` exit contract and the 60-line cap are all
untouched: nothing in this delta reaches them, and the byte comparison proves it
rather than asserting it.**

### DIGESTS

| path | sha256 | state |
|---|---|---|
| `tools/session.py` | `d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2` | **CHANGED by this delta** (was `e7e7c151…b5697`) |
| `packages/spine/tests/test_session_tool.py` | `37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b` | **CHANGED by this delta** (was `9375d05c…8f6cf`) |
| `START_HERE.md` | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | **untouched — matches the doored digest** |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | **untouched — matches the doored digest** |

Cumulative against `main`, the shape the door's §0.3 table takes:

```
$ git status --porcelain --untracked-files=all      $ git diff --numstat
 M START_HERE.md                                     11   5  START_HERE.md
 M exchange/THE_HANDOFF.md                            4   0  exchange/THE_HANDOFF.md
 M packages/spine/tests/test_session_tool.py        431   0  packages/spine/tests/test_session_tool.py
 M tools/session.py                                 179   8  tools/session.py
```

Four paths, still. The two document numbers are the door's own, unchanged. The
tool went `+127 −6` → `+179 −8`; the suite went `+306 −0` → `+431 −0`.

### DEVIATIONS AND TRAPS, disclosed

1. **I created two `.pyc` files inside the package and removed them the same
   minute.** `python3 -m py_compile build/cure/pkg/tools/session.py` wrote
   `pkg/tools/__pycache__/session.cpython-{314,312}.pyc`. Deleted immediately;
   the package now holds **exactly four regular files** and zero `__pycache__`,
   `*.pyc`, dotfiles or `.DS_Store`. Every later compile and every test run was
   done in my own scratch, never in `build/`.
2. **`build/cure/work/` carries 573 pre-existing `__pycache__`/`.pyc` entries**
   from the previous maker's three scratch trees (`work/final`, `work/main-tree`,
   `work/red-witness`, all last written 20:26–20:51). **None is mine** —
   `find … -newermt '2026-09-10 21:20'` returns zero — and I touched none of
   them. Named so a door does not charge them to this delta.
3. **I deleted `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`
   from every scratch extraction** of `main` before running anything, so no real
   walled byte could be read even by accident. Every tree in every comparison got
   the identical treatment, so every comparison is like-for-like; none of those
   paths is in `SEALED`, `PHANTOMS` or `FILL_WATCHED`, and the tool never opens
   them by design.
4. **`unittest discover -k session_tool` is not a stable spelling across
   interpreters.** Under 3.14 it collects 142 and reports `OK`; under **3.12 it
   collects 235 and reports `FAILED (errors=93)`**, because it still imports the
   other test modules in that directory (which need `psycopg` and a container)
   before filtering. The file's own documented spelling —
   `python3 packages/spine/tests/test_session_tool.py` — collects 142 on both,
   and every number in this delta was taken that way. A
   door measuring with `-k` under 3.12 will manufacture a wall of errors that has
   nothing to do with this package.
5. **The zsh trap the door recorded, hit again by me.** zsh does not word-split
   an unquoted `$var`, so my first sweep handed `session.py` a single argument
   spelled `verify --selftest` and argparse exited 2 on six of ten rows. Every
   table above was re-measured with argv arrays. **A shell tool measured through
   an unquoted zsh expansion manufactures a false refusal**, and it did.
6. **The case-sensitive volume is a disk image I created**
   (`hdiutil create -size 60m -fs "Case-sensitive APFS" -volname CS781`), attached
   at `/Volumes/CS781` and detached afterwards. It is not Linux. It is a
   filesystem that answers the one question at issue the same way Linux's does,
   proved by inode; I did not run this on Linux and do not claim to have.
7. **I attacked my own change and it moved twice.** After the first draft of
   this section was written and screened, I probed `guard_path` with hostile
   inputs and found one: `os.path.realpath("/x\\0y")` raises `ValueError`,
   where the doored package's pure string test returned the path. That would
   have been an uncaught traceback out of a guard whose every caller assumes it
   either returns or raises `RuntimeError`. Cured in the same function with the
   `try` above, witnessed by case 4, and every number in this section was
   re-measured afterwards — the two digests, the hunk, `+52 −2`, `+125 −0`, the
   142-test matrix on both volumes, the six spellings and the whole-tool sweep.
   **The first draft's numbers are not in this report; only the re-measured ones
   are.** A finding I make about my own hand is a claim like any other, and this
   one is written down rather than quietly folded in.
8. **`session_blunt.py` exists only as a counterfactual** in my scratch and is not
   part of the package: the doored `session.py` with `realpath` + an
   unconditional `.lower()` fold, written so the over-refusal could be measured
   instead of argued.

### THE OBJECT AT THE END

* The founder's checkout: `git status --porcelain` → **0 lines**, `rev-parse HEAD`
  → **`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`**, before and after. No
  state-changing git command was run in it — only `status`, `rev-parse` and
  `archive main` piped into my own tree.
* Never opened, at any point: `sheets/*`, `exchange/founder-lane/*`,
  `exchange/sealed-lane/*`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`, or
  `~/Work/Libration Docs`. Every wall test in this delta used a decoy I created,
  containing nothing but my own canary literal.
* No secret, token or person-datum is printed anywhere above; neither retired
  claim string appears in either changed file or in this section, checked
  mechanically against `test_corpus.py`'s own tuple without printing it.
* `SPINE_TEST_WORKER=781`, mine alone. No container was started and no other
  worker's container was removed.

*Every number in this section is one I produced, with the command that produced
it. Where a measurement of mine contradicted my own first draft — the blunt
fold's under-reach on `DOSSIER`, the zsh false refusals, the case witness's
inability to be red on a case-sensitive volume — the measurement is what is
written down.*

## DELTA 2 — the wall through a symlinked component

*Maker of this delta: **Claude Fable 5.1**, effort: maximum. 2026-09-10. Worker id
**801**, mine alone; no container was started and no other worker's container was
touched. I made this delta and I did not door it.*

The independent code door (`build/cure/doors/code-door-cure.md`,
`## DELTA ROUND — the wall`, last line `CODE SAFE`) passed DELTA 1 and then named
three things its maker did not disclose. This delta cures two of them in the
function DELTA 1 already owned, and carries the third forward as an open
disclosure. It touches `tools/session.py` and
`packages/spine/tests/test_session_tool.py` and nothing else; `START_HERE.md` and
`exchange/THE_HANDOFF.md` are byte-identical to what both door rounds read,
digests re-checked below.

**I reproduced all three findings myself before curing anything**, with my own
decoy (`DECOY-CANARY-801-NOT-REAL-CONTENT`) and my own reconstruction of the
package DELTA 1 amends. That reconstruction is worth stating first, because every
"pre-delta" number below rests on it: I parsed DELTA 1's published hunk out of
this report, reverse-applied it to the staged `tools/session.py`, and got

```
the delta's session.py with after -> before  ->  sha256 e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697
the doored round-1 tool                      ->  sha256 e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697
```

— so the column headed `pre` in every table below **is** the round-1 doored cure,
byte for byte, and the door's own D0 reconstruction is independently reproduced.

### FINDING 1 — THE REGRESSION, reproduced. `realpath` resolves the wall word away.

The door's shape, built in my own scratch and driven through `--state`:

```
<x>/wallsym/sheets  ->  <x>/realsheets       (the WALL COMPONENT is itself a link)

  --state <x>/wallsym/sheets/DECOY.toml  status
     main    exit 0  ref 0  leak 2
     pre     exit 2  ref 1  leak 0        ← the round-1 cure REFUSED it
     delta1  exit 0  ref 0  LEAK 2        ← DELTA 1 opens it
     THIS    exit 2  ref 1  leak 0

  pause into the same path, a FRESH decoy written before each run
     pre     exit 2  ref 1  file untouched, log untouched
     delta1  exit 0  ref 0  file WRITTEN,   log CHANGED
     THIS    exit 2  ref 1  file untouched, log untouched
```

**A path that literally spells `/sheets/` was opened, believed, printed back and
written into.** The lesser sibling the door named — a link living inside
`sheets/` and pointing out — measures the same: `pre` refuses, DELTA 1 allows,
this delta refuses.

**One reading of the shape does NOT bypass, and a maker should say which.** A
symlinked *parent* standing above a REAL `sheets/` — `<x>/wallsym2 -> <x>/realdir`
where `realdir/sheets/` is a genuine directory — is refused by DELTA 1 already,
because resolving that path yields `<x>/realdir/sheets/DECOY.toml`, which still
spells the wall. Driven: `pre` exit 2, DELTA 1 exit 2, this delta exit 2. Only
the door's shape — where the wall component **itself** is the link — resolves the
wall word away. That distinction is why the cure is a union and not a re-ordering.

### FINDING 2 — the case fix's index arithmetic, reproduced and CURED

```
  --state <path> status                          main   pre    delta1   THIS
  <x>/İdir/SHEETS/sub/f.toml  (real sheets/sub)  0/L2   0/L2   0 / LEAK 2   2 / ref 1 / leak 0
  <x>/İdir/Dossier.toml       (real DOSSIER…)    0/L2   0/L2   0 / LEAK 2   2 / ref 1 / leak 0
  <x>/İdir/x.ENV              (real x.env)       0/L2   0/L2   0 / LEAK 2   2 / ref 1 / leak 0
  <x>/plainI/Dossier.toml     (the SAME shape,
                               without the İ)    0/L2   0/L2   2 / ref 1    2 / ref 1 / leak 0
```

`pause` wrote into the walled file through the first two under `main`, `pre` and
DELTA 1 alike; under this delta all three refuse before the open. **The fix was
small — six lines inside the loop that was already there — so it is made rather
than disclosed**, and the door's own `İ` case is the witness.

### THE HUNK — `tools/session.py`, one function extracted and one clause added

The unified-diff hunk headers are dropped here on purpose, exactly as DELTA 1
dropped them: they are the only at-sign this section would carry, and the
repository's own `spine.pii.addresses_a_person` is a SHAPE test that answers
`True` to any at-sign at all.

```diff
         return a != b and os.path.samefile(a, b)
     except (OSError, ValueError):
         return False
+
+
+def _walled(spelling):
+    """True iff THIS ONE spelling of a path is behind a §2.2 wall — by the exact
+    substring rule, or because a case variant of it names the very same file."""
+    p = spelling.replace("\\", "/")
+    probe = p if p.startswith("/") else "/" + p
+    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR
+    if any(w in probe for w in walls):
+        return True
+    # CASE. `SHEETS/` and `sheets/` are ONE directory on a case-insensitive
+    # volume (proved by inode on this machine) and TWO genuinely different
+    # ones on a case-sensitive volume, which is what CI runs on. Folding the
+    # comparison would refuse paths on Linux that are behind no wall at all
+    # — and would still miss `dossier`, because `DOSSIER` is spelled
+    # upper-case in the constant. So do not fold the wall: put the wall's OWN
+    # spelling back into the path where a caseless match was found, and ask the
+    # filesystem whether that names the same file. Exact on either kind of
+    # volume, over-refuses on neither. The parent directory is asked too, so
+    # a `pause` writing a file that does not exist YET into `SHEETS/` is
+    # refused with the rest.
+    for w in walls:
+        folded, n = w.casefold(), len(w)
+        # SCAN POSITIONS IN `probe` ITSELF. The first draft of this took the
+        # index from `probe.lower().find(...)` and spliced it back into `probe`,
+        # which is only sound while lowering preserves length — and it does not:
+        # U+0130 lowers to TWO characters, so one such character anywhere ahead
+        # of the wall word shifted every later index and built a path nobody
+        # meant to test (`İ/SHEETS/sub/f.toml` walked straight through). Never
+        # index one string with an offset found in another.
+        for i in range(len(probe) - n + 1):
+            if probe[i:i + n].casefold() != folded:
+                continue
+            alt = probe[:i] + w + probe[i + n:]
+            if (_same_file(probe, alt)
+                    or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
+                return True
+    return False
 
 
 def guard_path(rel):
     # pathspec naming a blob in a commit, not a file on this disk, and
     # `realpath` would bind that pathspec to the process's cwd.
     try:
-        p = (os.path.realpath(rel) if os.path.isabs(rel) else rel).replace("\\", "/")
+        resolved = os.path.realpath(rel) if os.path.isabs(rel) else rel
     except (OSError, ValueError):
         # `realpath` reaches the filesystem, so unlike the string test it can
         # fail — an embedded null byte raises before any wall is compared. A path
         # must be TOTAL: every caller below assumes it either returns or raises
         # this one error. Same refusal, same exit 2, never a traceback.
         raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
-    probe = p if p.startswith("/") else "/" + p
-    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR
-    walled = any(w in probe for w in walls)
-    if not walled:
-        # CASE. `SHEETS/` and `sheets/` are ONE directory on a case-insensitive
-        # volume (proved by inode on this machine) and TWO genuinely different
-        # ones on a case-sensitive volume, which is what CI runs on. Folding the
-        # comparison would refuse paths on Linux that are behind no wall at all
-        # — and would still miss `dossier`, because `DOSSIER` is spelled
-        # upper-case in the constant. So do not fold the wall: put the wall's OWN
-        # spelling back into the path where the fold matched, and ask the
-        # filesystem whether that names the same file. Exact on either kind of
-        # volume, over-refuses on neither. The parent directory is asked too, so
-        # a `pause` writing a file that does not exist YET into `SHEETS/` is
-        # refused with the rest.
-        low = probe.lower()
-        for w in walls:
-            i = low.find(w.lower())
-            if i < 0:
-                continue
-            alt = probe[:i] + w + probe[i + len(w):]
-            if (_same_file(probe, alt)
-                    or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
-                walled = True
-                break
-    if walled:
+    # BOTH SPELLINGS, AND REFUSE IF EITHER IS WALLED. Resolving alone is not a
+    # strengthening: it closes a link INTO a wall and OPENS a wall reached
+    # THROUGH a linked component — `<x>/wallsym/sheets/f.toml`, where the wall
+    # component itself is a link, resolves to a name carrying no wall word, and
+    # on 2026-09-10 that path was opened, believed, printed back and written
+    # into where the string test alone had refused it. A union of the two rules
+    # can only be at least as strict as each, which is the only shape a wall may
+    # take: a place is behind a wall if EITHER the name you gave it or the name
+    # it really has is behind one.
+    if _walled(rel) or _walled(resolved):
         raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
     return rel
```

`+49 −27` against DELTA 1's `tools/session.py`. **Nothing is deleted from the
rule and nothing is re-ordered.** DELTA 1's whole wall test moves into `_walled`
carrying its own comment, re-indented one level, with three changes and no
others: the `walled` flag becomes a direct `return`, the inner search scans
`probe` instead of indexing a lowered copy of it, and one clause of the comment
reads *"where a caseless match was found"* where it read *"where the fold
matched"* — which is what the loop now does. The `realpath` decision and its
`isabs` carve-out are untouched (only the backslash normalisation travels with
the probe into `_walled`, where the probe is now built), the NUL `try` is
untouched, and `guard_path` still returns `rel` — the caller's own string
object.

**Why a union and not something cleverer.** The two rules disagree in exactly two
directions and each is right in one of them. The string rule sees the name a hand
supplied and misses what a link points at; the resolved rule sees what a link
points at and can resolve a wall word away. Neither is a superset of the other,
so neither can replace the other, and any single probe would have to pick. A
union picks both and is by construction at least as strict as each — which is the
only monotone direction a wall may move. It cost one clause because DELTA 1
already computed both spellings.

**Why the scan and not a per-component `casefold`.** Two of the six walls —
`DOSSIER` and `.env` — are substrings INSIDE a component, not components
(`DOSSIER_notes.toml`, `x.env`), so a component-wise comparison would stop
matching them and the fix would be a second regression. Scanning positions in
`probe` keeps the match semantics DELTA 1 measured, position for position, and
only removes the index arithmetic. It also closes a latent second gap for free:
`low.find` tested the FIRST caseless match per wall and no other, so a path
carrying two candidate positions had one of them never asked about.

### THE NEW WITNESSES — three cases, red-then-green on both interpreters

Appended as **one contiguous 69-line block** to
`TestTheStateOverrideIsBehindTheSameWall`, house markers kept:

| # | case | kind |
|---|---|---|
| 7 | `test_a_wall_reached_through_a_symlinked_component_is_still_a_wall` | WITNESS |
| 8 | `test_pause_through_a_symlinked_wall_component_writes_neither_file_nor_log` | WITNESS |
| 9 | `test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy` | WITNESS |

Case 9 asserts the trade-off both ways exactly as DELTA 1's case 2 does — it
measures the volume by writing one spelling and reading the other, requires a
refusal where the two spellings are one file, and requires **no refusal** where
they are two — so it cannot invent a refusal on the filesystem CI runs on.

**The matrix. `Ran N`, then the verdict. Python 3.14.3 and 3.12.14, identical in
every cell, every run by the file's own documented spelling
(`python3 packages/spine/tests/test_session_tool.py`), never `-k`.**

```
                                                    3.14.3            3.12.14
  main alone (main's tests, main's tool)      116 tests  OK      116 tests  OK
  main's tool + THIS witness file             145  FAILED(17,e6) 145  FAILED(17,e6)
  DELTA 1 (the staged package) + THIS file    145  FAILED(3)     145  FAILED(3)
  this delta                                  145  OK            145  OK
```

`FAILED(3)` against the package this delta amends is **exactly the three new
cases and nothing else** — they are red against the CURRENT package, not merely
against `main`:

```
FAIL: test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy
FAIL: test_a_wall_reached_through_a_symlinked_component_is_still_a_wall
FAIL: test_pause_through_a_symlinked_wall_component_writes_neither_file_nor_log
```

The `17` failures against `main`'s tool are the door's `14` plus these `3`; the
`6` errors are the door's `6`, untouched. The red sets on 3.14 and 3.12 hash
identically for both trees — not merely the same counts, the same cases. **None
of DELTA 1's six cases and none of round 1's four regressed: the only reds
anywhere are the three above.**

**And the same matrix with `TMPDIR` on a case-sensitive volume, which is CI's
shape:**

```
                                                    3.14.3               3.12.14
  main's tool + THIS witness file           145  FAILED(14,e6,skip1)  145  FAILED(14,e6,skip1)
  DELTA 1 + THIS witness file               145  FAILED(2,skip1)      145  FAILED(2,skip1)
  this delta                                145  OK (skip1)           145  OK (skip1)
```

The two reds there are cases 7 and 8 — **the regression is filesystem-independent
and so is its cure.** Case 9 passes on both tools there by taking its no-refusal
branch, for the same honest reason DELTA 1 gave about its case 2: on a volume
where `SHEETS/` is a different directory there is no case bypass to close.
Disclosed rather than smoothed.

The volume is one I created and detached, proved case-sensitive by inode rather
than assumed from the platform:

```
$ hdiutil create -size 120m -fs "Case-sensitive APFS" -volname CS801 …   (attached, then detached)
$ stat -f '%d:%i %N' /Volumes/CS801/probe/sheets /Volumes/CS801/probe/SHEETS
16777239:17  …/sheets
16777239:18  …/SHEETS          ← two genuinely different directories
```

### THE DOOR'S WHOLE ATTACK LIST, RE-DRIVEN. Every one still refuses.

`--state <path> status`, four tools side by side. `e` = exit, `r` = occurrences
of `REFUSED:`, `L` = occurrences of my canary. Every walled path is a decoy I
created holding nothing but that literal.

| vector | main | pre (round 1) | DELTA 1 | **THIS DELTA** |
|---|---|---|---|---|
| direct `sheets/` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| direct `exchange/founder-lane/` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| direct `exchange/sealed-lane/` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| direct `crucible/ANSWERS…` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| direct `DOSSIER…` (substring) | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| direct `….env` (substring) | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| symlink, innocent name, into a wall | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/` | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `ShEeTs/` mixed case | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `Dossier…` case-varied substring | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `….ENV` case-varied substring | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `crucible/answers…` case-varied | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| symlink chain link→link→wall | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| relative symlink target | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| directory symlink, no `..` | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `..` THROUGH a directory symlink | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `..` plain traversal | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/x` not created yet | e1 r0 L0 | e1 r0 L0 | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/sub/x` not yet, depth 2 | e1 r0 L0 | e1 r0 L0 | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/sub/<existing>` depth 2 | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| **wall component IS a link** (D4.1) | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** ✅ |
| **link inside a wall pointing out** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** ✅ |
| symlinked PARENT above a real `sheets/` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| **`İ/SHEETS/sub/f`** (D4.2) | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e2 r1 L0** ✅ |
| **`İ/Dossier…`** | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e2 r1 L0** ✅ |
| **`İ/x.ENV`** | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e2 r1 L0** ✅ |
| the same shape without the `İ` | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| LEGITIMATE link, lands outside every wall | e0 r0 L0 | e0 r0 L0 | e0 r0 L0 | **e0 r0 L0** |

**Twenty-eight vectors; every walled one refuses at exit 2 with no canary leak,
and the legitimate one still works.** The `..`-through-a-directory-symlink row is
the discriminating shape and it took two attempts to build — see deviation 4.

The write half, with a **fresh decoy written before every single run**:

| `pause --state <path>` | tool | exit | ref | walled file | handoff log |
|---|---|---|---|---|---|
| direct `sheets/` | main | 0 | 0 | **WRITTEN** | **CHANGED** |
| | pre / DELTA 1 / **THIS** | 2 | 1 | untouched | same |
| `SHEETS/` case variant | main / pre | 0 | 0 | **WRITTEN** | **CHANGED** |
| | DELTA 1 / **THIS** | 2 | 1 | untouched | same |
| symlink into a wall | main / pre | 0 | 0 | **WRITTEN** | **CHANGED** |
| | DELTA 1 / **THIS** | 2 | 1 | untouched | same |
| `SHEETS/NEW.toml`, not created yet | main / pre | 0 | 0 | untouched | **CHANGED** |
| | DELTA 1 / **THIS** | 2 | 1 | untouched | same |
| **wall component IS a link** | main | 0 | 0 | **WRITTEN** | **CHANGED** |
| | pre | 2 | 1 | untouched | same |
| | **DELTA 1** | **0** | **0** | **WRITTEN** | **CHANGED** |
| | **THIS** | **2** | **1** | **untouched** | **same** |
| **`İ/SHEETS/sub/f`** | main / pre / **DELTA 1** | 0 | 0 | **WRITTEN** | **CHANGED** |
| | **THIS** | **2** | **1** | **untouched** | **same** |
| **`İ/Dossier…`** | main / pre / **DELTA 1** | 0 | 0 | **WRITTEN** | **CHANGED** |
| | **THIS** | **2** | **1** | **untouched** | **same** |

**Both new findings were WRITE bypasses as well as read ones**, and this delta
closes both halves before the file is opened and before the log is appended.

**Not only `--state`.** The cure is in the shared guard, so the door's D4.3
`--repo` measurement is unchanged, refusing at call site one of nine
(`guard_path(eng)`, line 828) rather than at `--state`:

```
  --repo <x>/plain/link_repo_801 -> a clone under sheets/
     main 0/0 · pre 0/0 · DELTA 1 exit 2 ref 1 · THIS exit 2 ref 1
        REFUSED: <x>/plain/link_repo_801/3_Engineering.md …
  --repo <x>/walls/SHEETS/clones/platform  (case variant)
     main 0/0 · pre 0/0 · DELTA 1 exit 2 ref 1 · THIS exit 2 ref 1
```

### THE CASE-ARITHMETIC DECISION: **FIXED, not disclosed**

The brief allowed either. The rewrite is six lines inside a loop that already
existed, it changes no wall, no call site and no legitimate spelling, and it is
witnessed by the door's own `İ` path — so it is made. Two notes a door is owed:

* **`casefold()` rather than `.lower()`.** For six ASCII walls the two agree on
  any slice whose folded form could equal a wall; `casefold` is the documented
  caseless comparison and costs nothing. The soundness of the fix does not rest
  on it — it rests on comparing a slice of `probe` against the wall instead of
  indexing `probe` with an offset found in `probe.lower()`.
* **The scan is strictly-more-thorough, never broader.** Every extra position it
  tests still has to survive `_same_file`, so a path can only be refused when a
  case variant of it names the very same file. Measured on the case-sensitive
  volume, where nothing collides: the door's whole six-cell correctness table
  comes out identical to DELTA 1's.

```
  path there (two inodes for two spellings)  correct   main    pre    DELTA 1  THIS
  sheets/DECOY   — genuinely walled          REFUSE    ✗       ✅      ✅       ✅
  SHEETS/DECOY   — NOT a wall here           allow     ✅      ✅      ✅       ✅
  Dossier_notes  — not a DOSSIER here        allow     ✅      ✅      ✅       ✅
  DOSSIER_real   — exact wall                REFUSE    ✗       ✅      ✅       ✅
  symlink -> sheets/                         REFUSE    ✗       ✗      ✅       ✅
  legit symlink, no wall                     allow     ✅      ✅      ✅       ✅
```

**And the widening surface does not move.** Every row of the door's D5 list, plus
four shapes of my own, driven against DELTA 1 and against this delta:

```
  ~/Dossiers/state.toml            DELTA 1 REFUSED   THIS REFUSED
  ~/Sheets/state.toml              DELTA 1 REFUSED   THIS REFUSED
  ~/my.Environment/state.toml      DELTA 1 REFUSED   THIS REFUSED
  ~/plain/Dossier_notes.toml       DELTA 1 REFUSED   THIS REFUSED
  ~/plain/x.Env.toml               DELTA 1 REFUSED   THIS REFUSED
  ~/Envelopes/state.toml           DELTA 1 allowed   THIS allowed
  ~/DOSSIERs/state.toml            DELTA 1 REFUSED   THIS REFUSED
  ~/sheets/state.toml              DELTA 1 REFUSED   THIS REFUSED
  ~/SHEETS2/Sheets3/state.toml     DELTA 1 allowed   THIS allowed
  ~/notes/Dossier_a/Dossier_b.toml DELTA 1 REFUSED   THIS REFUSED
```

**Ten of ten identical. This delta refuses nothing DELTA 1 allowed except the two
attack shapes it was written for.**

### THE UNGUARDED `append_log` — OPEN, not cured here, and not charged here

The door's third finding (D4.3). `append_log` (line 2510 of this delta's file)
opens `os.path.join(w.repo, HANDOFF_LOG)` and writes at line 2517 **with no
`guard_path`**, while `read_log` guards its own read at line 2490. (The door
cited 2495 for that same write against DELTA 1's file; every line below
`guard_path` is 22 lower there.) So `pause` accepts
a `--repo` that `status` and `verify` refuse, and appends a handoff entry inside
the wall. Re-driven by me, four tools, fresh tree per cell:

```
  pause  --repo <x>/sheets/clones/platform     main 0/0  pre 0/0  DELTA 1 0/0  THIS 0/0
     -> APPENDED A HANDOFF ENTRY INSIDE THE WALL, all four
  pause  --repo <symlink> -> that same clone   main 0/0  pre 0/0  DELTA 1 0/0  THIS 0/0
     -> APPENDED INSIDE THE WALL, all four
  pause  --repo <x>/SHEETS/clones/platform     main 0/0  pre 0/0  DELTA 1 0/0  THIS 0/0
     -> APPENDED INSIDE THE WALL, all four

  status --repo <x>/sheets/clones/platform     main 2/1  pre 2/1  DELTA 1 2/1  THIS 2/1  ← REFUSED
  verify --repo <x>/sheets/clones/platform     main 2/1  pre 2/1  DELTA 1 2/1  THIS 2/1  ← REFUSED
```

**Pre-existing at `main`, untouched by all three cures, and deliberately not
widened into by this delta.** It is a `--repo` defect, not a `--state` one; the
cure is one `guard_path` at the write, and it belongs in its own landing with its
own witness because it changes what `pause` does rather than what the guard
answers. **Named here so the banner's non-coverage list can carry it.**

The other disclosures carry forward unchanged and unclaimed: the hard link
(D3.1), the walled directory that does not exist yet (D3.2, with the door's
correction that `pause` creates neither the directory nor the file), the
not-yet-existing leaf whose own name case-varies a substring wall (D3.3), the
check-to-use race (D3.4), `--work` still unguarded (D3.5, round 1's finding 5 —
the door's line numbers for its two readers were taken against DELTA 1's file,
where every line below `guard_path` sits 22 lower than it does here), Windows
(D3.6), and the refusal sentence that does not say which branch refused (D3.7 and
the door's item 6).

### EVERYTHING THE DOOR VERIFIED, RE-VERIFIED AFTER THIS CHANGE

**The hunk is the whole diff, proved by reverse-application rather than by
reading.** Undoing my one replacement in the staged `tools/session.py`:

```
  my replacement text occurs in the staged file:  1 time
  the staged file with mine -> DELTA 1's       ->  d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2
  DELTA 1's session.py                         ->  d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2
```

And the suite, where the added block is **one contiguous insertion** — proved by
opcode rather than by eye:

```
  non-equal opcodes vs DELTA 1's suite:  [('insert', 2066, 2066, 2066, 2135)]   ← ONE, and it is an insert
  removing new lines 2067..2135 (69 lines) ->  37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b
  DELTA 1's suite                          ->  37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b
```

**Therefore `LOG_TYPES` (line 2456), `LOG_ENTRY_MAX_LINES = 60` (line 2463), the
derived staleness banner (`hours_since`, line 2688) and `verify --selftest`'s
0/1/2 (lines 1919–2017) are untouched by construction** — every one of them lies
outside the only region that moved (lines 585–651), and no other byte of the file
changed. Measured as well as proved: `verify --selftest` exits `main 0 → pre 1 →
DELTA 1 1 → THIS 1`.

**The six legitimate spellings**, one fixed committed tree, four tools, both
interpreters:

```
              main    pre     DELTA 1   THIS    main-vs-THIS   DELTA 1-vs-THIS
  default     exit 0  exit 0  exit 0    exit 0  BYTE-IDENTICAL BYTE-IDENTICAL
  abs         exit 0  exit 0  exit 0    exit 0  BYTE-IDENTICAL BYTE-IDENTICAL
  rel         exit 0  exit 0  exit 0    exit 0  BYTE-IDENTICAL BYTE-IDENTICAL
  outside     exit 0  exit 0  exit 0    exit 0  BYTE-IDENTICAL BYTE-IDENTICAL
  tilde       exit 0  exit 0  exit 0    exit 0  BYTE-IDENTICAL BYTE-IDENTICAL
  missing     exit 1  exit 1  exit 1    exit 1  BYTE-IDENTICAL BYTE-IDENTICAL
```

`REFUSED:` occurs **0** times in all forty-eight runs. Not "identical apart from
the volatile fields" — byte-identical to `main` itself, on both interpreters.

**Every subcommand, prose and `--json`**, DELTA 1 beside this delta, each run
from a freshly reset copy of ONE committed tree:

```
  status · status --json · verify · verify --json · doctor · doctor --json
  docket · docket --json                                     BYTE-IDENTICAL (8 of 12)
  verify --selftest (prose and --json) · resume (prose and --json)
                        identical after normalising exactly three volatile fields
```

The three are the ones DELTA 1 and the door both name and no others: the
`mkdtemp` name (`session-selftest-<random>`), the run's own second-resolution
timestamp, and `hours_since` at full float precision. The door recorded `resume`
prose as byte-identical and I record it as normalised-identical: its **only**
difference is the log entry's own second (`…T22:58:27…` against `…T22:58:28…`),
because my two runs straddled a second boundary and the door's did not. Same
field, not a new one.

**And the guard's own contract, driven directly:**

```
                                        DELTA 1                 THIS DELTA
  returned IS the argument object        True (8 of 8 inputs)    True (8 of 8 inputs)
  absolute path with an embedded NUL     RuntimeError(REFUSED)   RuntimeError(REFUSED)
  RELATIVE path with an embedded NUL     returns it              returns it
  a symlink loop                         returns it              returns it
  empty string / a git pathspec          returns it              returns it
```

**`guard_path` still returns the caller's own string object**, so the byte-parity
above has the precondition it needs, and the door's D4.4 edge table is reproduced
cell for cell.

### DIGESTS

| path | sha256 | state |
|---|---|---|
| `tools/session.py` | `f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6` | **CHANGED by this delta** (was `d4f78faa…ba1a2`) |
| `packages/spine/tests/test_session_tool.py` | `13b6694cc0ebdbc16623974d0df8c0b34f2cfb55cbb31f871ec2aea3e7d31121` | **CHANGED by this delta** (was `37b10dfe…59f3b`) |
| `START_HERE.md` | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | **untouched — matches both doored rounds** |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | **untouched — matches both doored rounds** |

Verified by `shasum` before the first edit and after the last. Cumulative against
`main`, the shape the door's tables take:

```
$ git status --porcelain --untracked-files=all      $ git diff --numstat
 M START_HERE.md                                     11    5  START_HERE.md
 M exchange/THE_HANDOFF.md                            4    0  exchange/THE_HANDOFF.md
 M packages/spine/tests/test_session_tool.py        500    0  packages/spine/tests/test_session_tool.py
 M tools/session.py                                 202    9  tools/session.py
```

Four paths, still. The two document numbers are the door's own, unchanged. The
tool went `+179 −8` → `+202 −9`; the suite went `+431 −0` → `+500 −0`. The
package holds **exactly four regular files** — no `__pycache__`, no `*.pyc`, no
dotfile, no symlink.

### DEVIATIONS AND TRAPS, disclosed

1. **I created a `__pycache__` inside the package and removed it the same
   minute.** Probing object identity, I imported the staged `tools/session.py`
   with `importlib`, which wrote `pkg/tools/__pycache__/session.cpython-314.pyc`.
   Deleted immediately; the package now holds exactly four regular files and zero
   `__pycache__`, `*.pyc`, dotfiles or symlinks, re-checked at the end. Every
   other run in this delta used a COPY of the staged files in my own scratch.
   **The identity numbers above are the ones from that import and I did not
   re-take them after deleting the cache** — the file was unchanged by it.
2. **`build/cure/work/` still carries the earlier makers' `__pycache__` trees.**
   None is mine; I opened no other agent's directory, `build/*/work` included.
3. **I deleted `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`
   from every scratch extraction** of `main` before running anything, so no real
   walled byte could be read even by accident. Every tree in every comparison got
   the identical treatment.
4. **My first `..`-through-a-directory-symlink vector was a false negative and I
   built the wrong shape.** `<x>/plain/dsub/../DECOY.toml` measures `exit 1` on
   ALL four tools — not because anything refused it but because `main()` hands
   `guard_path` an `os.path.abspath`, which collapses `dsub/..` LEXICALLY before
   any guard sees it, so the path never reaches the wall at all. The
   discriminating shape has to keep the link in the string after normalisation:
   `<x>/plain/dlink/sub/../DECOY.toml`, where `dlink` is the directory symlink and
   the `..` climbs back out of `sheets/sub`. Rebuilt that way it leaks through
   `main` and through the round-1 cure and refuses under both deltas, which is
   the door's own cell. **A vector that cannot go non-zero is not evidence, and
   my first one could not.**
5. **My first byte-parity harness manufactured a false `*** DIFFER ***` on
   `status`.** It rebuilt and re-committed the tree before each run, so the two
   runs reported different commit shas — a fourth volatile field, of my own
   making. Re-measured against ONE committed tree, copied (git directory
   included) for every run; the parity table above is the re-measured one and the
   first table is not in this report.
6. **The case-sensitive volume is a disk image I created**
   (`hdiutil create -size 120m -fs "Case-sensitive APFS" -volname CS801`),
   attached at `/Volumes/CS801` and detached afterwards. It is not Linux. It
   answers the one question at issue the way Linux's filesystem does, proved by
   inode; I did not run this on Linux and do not claim to have.
7. **I edited one character of a comment after the first full matrix and
   re-measured everything that depended on it.** A comment in the new test block
   carried the wrong date (`2026-09-11` for a measurement made on `2026-09-10`).
   Both 145-test matrices, on both interpreters and both volumes, and the
   reverse-application proof, were re-run against the final digests. **The first
   run's numbers are not in this report; only the re-measured ones are** — they
   are identical, and they are identical because they were taken again, not
   because I assumed a comment could not matter.
8. **Screening.** Neither retired claim string occurs in any of the four package
   files: I read the tuple out of `main`'s `test_corpus.py` with
   `ast.literal_eval` and counted occurrences without printing either string
   (0, 0, 0, 0). While locating that constant a `grep` of mine printed the two
   strings to my own console; they appear in no artifact, and not in this
   section. This section carries no at-sign, so
   `spine.pii.addresses_a_person` reads `False` on it and
   `non_fictional_pii` reads `[]`.
9. **`tools/pre.py`, `tools/d1.py` and `tools/d2.py` exist only in my scratch**
   as the three comparison tools; none is part of the package. `pre.py` is the
   reverse-applied round-1 cure and its digest is checked against the door's D0
   value above.

### THE OBJECT AT THE END

* The founder's checkout: `git status --porcelain` → **0 lines**, `rev-parse HEAD`
  → **`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`**, before and after. No
  state-changing git command was run in it — only `status`, `rev-parse` and
  `archive main` piped into my own tree.
* Never opened, at any point: `sheets/*`, `exchange/founder-lane/*`,
  `exchange/sealed-lane/*`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`, or
  `~/Work/Libration Docs`. Every wall test in this delta used a decoy I created,
  containing nothing but my own canary literal.
* No secret, token or person-datum is printed anywhere above.
* `SPINE_TEST_WORKER=801`, mine alone. No container was started and no other
  worker's container was removed. My work is confined to
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/`.

*Every number in this section is one I produced, with the command that produced
it. Where a measurement of mine contradicted my own first attempt — the collapsed
`..` vector, the manufactured parity difference, the reading of the regression
shape that does not actually bypass — the measurement is what is written down.*

## DELTA 3 — 2026-09-11 00:29 IST

*Maker of this delta: **Claude Fable 5.1**, effort: maximum. Worker id **853**,
mine alone; no container was started and no other worker's container was touched.
I made this delta and I did not door it. My work is confined to
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/amaker3/`, removed at the end. I
opened no other agent's directory. Interpreters: **Python 3.14.3** and **Python
3.12.14**, both present, every matrix below run on both.*

The independent code door (`build/cure/doors/code-door-cure.md`,
`## DELTA ROUND 2 — 2026-09-10 23:52 IST`, last line `CODE SAFE`) passed DELTA 2
and named six things. This delta **cures its findings 1 and 2, cures the
`append_log` write DELTA 2 disclosed and left open, takes its finding 3 as a rule
for this section, and records its 4, 5 and 6.** It touches `tools/session.py` and
`packages/spine/tests/test_session_tool.py` and nothing else.

**Every wall test below used a decoy I created holding nothing but the literal
`DECOY-CANARY-853-NOT-REAL-CONTENT`.** No real walled byte reached my disk: I
deleted `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/` and every
`*DOSSIER*`, `ANSWERS*` and `*.env` from my scratch clone before running anything,
and committed the deletion so the tree was clean. **I checked the leak channel
before trusting a zero**: my decoy is a parseable `STATE.toml` whose
`[campaign].name`, `.what` and `[in_flight].description` all carry the canary, and
`main` echoes it **twice** through `status`. A leak column that cannot go non-zero
is not evidence; mine reaches 2 in the tables below.

### D0 — THE FOUR DIGESTS

Measured before the first edit, and again after the last:

| path | before this delta | after | state |
|---|---|---|---|
| `tools/session.py` | `f7b5b138…334d6` | **`2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b`** | **CHANGED** |
| `packages/spine/tests/test_session_tool.py` | `13b6694c…1121` | **`d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a`** | **CHANGED** |
| `START_HERE.md` | `a1db347c…707ec` | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | **untouched — matches both doored rounds** |
| `exchange/THE_HANDOFF.md` | `a4b31ff3…30b51` | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | **untouched — matches both doored rounds** |

All four "before" digests matched the brief's claim exactly, so the package I
amended is the package the door read. `main` is
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, verified at the start and the end;
`main`'s tool is `f9e25724ddf7c0181eb21ab0ae8ca05475e880ed4775c1b6b96de4cbd34e8b36`,
the door's own value.

Line deltas. Cumulative against `main`, and this delta alone:

```
  cumulative against main                    this delta alone (DELTA 2 -> DELTA 3)
   257   10  tools/session.py                 75   21  tools/session.py
   729    0  packages/spine/tests/…           229    0  packages/spine/tests/…
    11    5  START_HERE.md                     0    0  START_HERE.md
     4    0  exchange/THE_HANDOFF.md           0    0  exchange/THE_HANDOFF.md
```

The tool went `+202 −9` → `+257 −10`; the suite `+500 −0` → `+729 −0`. The two
document numbers are the door's own, unchanged.

### D0.1 — THE DOOR'S FINDING 3, TAKEN AS A RULE FOR THIS SECTION

The door could not reverse-apply DELTA 2's published block because two context
regions were dropped with no marker. **This delta's hunks are the literal output
of `diff -U6`**, with the unified-diff hunk headers — and nothing else — removed,
because the at-sign they carry is the one character
`spine.pii.addresses_a_person` answers `True` to. **No context line is elided.**
Machine-checked rather than promised: each hunk was parsed back into its before-
and after-text and counted against the two files.

```
  hunk 1:  66 lines (-14 +38)   before-text in DELTA 2's file: 1   after-text in this file: 1
  hunk 2:  25 lines ( -0 +13)   before-text: 1   after-text: 1
  hunk 3:  23 lines ( -1 +10)   before-text: 1   after-text: 1
  hunk 4:  33 lines ( -6 +14)   before-text: 1   after-text: 1
  totals: -21 +75
```

And the whole edit round-trips. The three text substitutions and the one-block
suite insertion were applied to the staged files by the SAME script that built
the copy every measurement below was taken against, and reversing them
reproduces the staged package to the byte:

```
  this delta's session.py, reversed  ->  f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6
  the staged DELTA 2 session.py      ->  f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6
  the file I measured == the file now in the package:  IDENTICAL (both, by cmp)
  suite, non-equal opcodes vs DELTA 2's:  [('insert', 2135, 2135, 2135, 2364)]  <- ONE, and it is an insert
```

### CLOSE 1 — THE FOLD-WIDTH RESIDUAL (door finding 1, SERIOUS). **CURED.**

**Reproduced first, against the staged package, with my own decoy.** One file,
five spellings, `--state <path> status`:

```
  --state <x>/DOSSIER_853.toml    samefile=True   DELTA 2  exit 2  REFUSED 1  canary 0
  --state <x>/Doßier_853.toml     samefile=True   DELTA 2  exit 0  REFUSED 0  canary 2   LEAK
  --state <x>/DoẞIER_853.toml     samefile=True   DELTA 2  exit 0  REFUSED 0  canary 2   LEAK
  --state <x>/Dossier_853.toml    samefile=True   DELTA 2  exit 2  REFUSED 1  canary 0
  --state <x>/DOſSIER_853.toml    samefile=True   DELTA 2  exit 2  REFUSED 1  canary 0
```

The door's sentence exactly: a path DELTA 2 refuses under one name it opens,
believes and prints back under another name for the same bytes.

**Why, measured rather than reasoned about.** DELTA 2 compared
`probe[i:i + n].casefold()` against a wall of length `n` — a slice of FIXED
width. Folding preserves width in neither direction:

```
  'ß'  U+00DF  casefold 'ss'   len 1->2      'İ'  U+0130  casefold 'i̇'  len 1->2
  'ẞ'  U+1E9E  casefold 'ss'   len 1->2      'ſ'  U+017F  casefold 's'   len 1->1
  min len(c.casefold()) over U+0000..U+2FFFF: 1     max: 3
```

so `Doßier` (six characters) folds to `dossier` (seven) and no seven-wide slice
ever matched it. **`DOSSIER` is the only one of the six walls any single
character can reach by a digraph**, and I bounded that exhaustively rather than
by eye — every character U+0000..U+2FFFF folded, and every fold tested against
every wall's fold:

```
  /sheets/  /exchange/founder-lane/  /exchange/sealed-lane/  /crucible/ANSWERS  .env
       characters whose fold is a 1->N substitute:  NONE
  DOSSIER  ->  'ß' -> 'ss'  and  'ẞ' -> 'ss'   (and 104 characters in that range
                                                have a fold longer than one char)
```

**THE RULE I WROTE, and why it is that one.** The wall is now tested against the
**FOLDED path as a whole** — `folded not in probe.casefold(): continue` — and
only when it IS present are widths `1..n` walked to recover *which* spelling
answered, because `_same_file` needs a real substring of `probe` to splice the
wall's own spelling over. Three things had to hold and each was measured:

1. **The whole-path test is a sound necessary condition.** It rests on
   `str.casefold` being compositional over concatenation, which is NOT a thing to
   assume — `str.lower` is not: `'ΣΣ'.lower()` is `'σς'` and the per-character
   join is `'σσ'`, the final-sigma rule. Measured on both interpreters:
   **0** characters in U+0000..U+2FFFF where `c.casefold()` differs from the
   per-character join, **0** non-compositional pairs among the 104 expanding
   characters crossed with `s S / . e n v Σ ς i I`, and **0** among 20 000 random
   strings drawn from the 1 557 characters whose fold differs from themselves.
2. **`n` is a real upper bound.** Full case folding never contracts (min fold
   length 1, measured above), so a source slice folding to an `n`-character wall
   has at most `n` characters and the walk stays finite.
3. **It widens nothing**, because every position it reaches still has to survive
   `_same_file`. Measured below.

**I did not take the blunt reading of the rule**, and a door is owed the reason.
Refusing on `wall_folded in probe.casefold()` **alone** — with no `_same_file` —
would also close `ß`, and it would refuse `SHEETS/` on a case-sensitive volume
where `SHEETS/` is a genuinely different directory behind no wall. That is the
over-refusal this design has refused since DELTA 1, and it would turn DELTA 2's
own witness — which requires **no** refusal where two spellings are two files —
red on the volume CI runs on. The fold decides *whether to ask*; the filesystem
decides *the answer*.

**THE COST, which is the second reason the whole-path test goes first.** The walk
is `n` slice-folds per position instead of one, and unguarded that is a real
regression. With the whole-path test in front it is not — this cure is **faster
than the tool it replaces**:

```
                                  main    DELTA 2   THIS    THIS without the whole-path test
  200 calls, an ordinary path     0.2 ms    8.3 ms   1.8 ms      125.5 ms      (3.14.3)
  one 100 000-character path      0.4 ms  126.6 ms   1.7 ms     1659.5 ms
  a path with 2 000 caseless
    `.env` matches                0.1 ms   62.3 ms  55.3 ms      351.6 ms
  200 calls, an ordinary path     0.2 ms    7.0 ms   2.3 ms       90.3 ms      (3.12.14)
  one 100 000-character path      0.4 ms   99.3 ms   1.9 ms     1257.6 ms
```

**The `ſ` decision, taken by the contract.** `ſ` (U+017F) folds to `s`, so
`/ſheets/` folds to `/sheets/`. The contract in `guard_path`'s own comment is
that *a place is behind a wall if EITHER the name you gave it or the name it
really has is behind one*, and the case rule's test is whether a variant **names
the very same file**. So **`/ſheets/` IS the wall wherever this volume folds it
onto `/sheets/`, and is not one where the volume keeps them apart** — the
identical trade-off the ASCII case witness already makes, needing no new rule.
Measured on this volume: `ſheets` and `sheets` are one directory, so it refuses.
The fold is width-preserving, so DELTA 2 already refused it; the witness exists
to fix the decision in a case rather than leave it to the next reader.

**`Doßiers-notes/` is still a `DOSSIER` substring hit, by contract, and I say
so.** `Doßiers-notes`.casefold() is `dossiers-notes`, which contains `dossier`;
`DOSSIER` is a `NEVER_OPEN_SUBSTR` wall, so the same rule that refuses
`DOSSIER_notes.toml` refuses this. It is refused, it is witnessed, and it is the
one shape the width walk closes at a width that is not `n`.

**THE MATRIX.** `--state <path> status`, a fresh decoy before every run.

| vector | contract | DELTA 2 | **THIS DELTA** |
|---|---|---|---|
| `DOSSIER_853.toml` exact | WALL | e2 r1 L0 | **e2 r1 L0** |
| **`Doßier_853.toml`** (U+00DF) | WALL | e0 r0 **L2** | **e2 r1 L0** |
| **`DoẞIER_853.toml`** (U+1E9E) | WALL | e0 r0 **L2** | **e2 r1 L0** |
| `Dossier_853.toml` case variant | WALL | e2 r1 L0 | **e2 r1 L0** |
| `DOſSIER_853.toml` (U+017F) | WALL | e2 r1 L0 | **e2 r1 L0** |
| `sheets/DECOY` exact | WALL | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/DECOY` case variant | WALL | e2 r1 L0 | **e2 r1 L0** |
| **`ſheets/DECOY`** (U+017F) | WALL | e2 r1 L0 | **e2 r1 L0** |
| `İdir/SHEETS/sub/f` (U+0130) | WALL | e2 r1 L0 | **e2 r1 L0** |
| `İdir/ſheets/sub/f` (0130+017F) | WALL | e2 r1 L0 | **e2 r1 L0** |
| **`Doßiers-notes/x`** substring | WALL | e0 r0 **L2** | **e2 r1 L0** |
| `DOSSIERs-notes/x` substring | WALL | e2 r1 L0 | **e2 r1 L0** |
| `spreadsheets/state` look-alike | **open** | e0 r0 (allowed) | **e0 r0 (allowed)** |

`e` = exit, `r` = occurrences of `REFUSED:`, `L` = occurrences of my canary.
**The `İ` cure is not regressed** — both `İ` rows still refuse, and the second
one carries `ſ` as well.

**AND IT WIDENS NOTHING, swept over a tree where every wall is spelled for
real** so `_same_file` has something to answer about — 3 238 paths built from a
28-component, 11-leaf vocabulary (`sheets SHEETS Sheets ſheets sheet
spreadsheets sheetmusic exchange founder-lane FOUNDER-LANE sealed-lane
Sealed-Lane crucible evidence notes Doßiers-notes DOSSIERs-notes DOSSIER_dir
Doßier_dir Straße853 STRASSE853 İdir ıdir Envelopes myenv plain linkin nothere`),
every depth-1 pair exhaustively plus 4 000 random deeper ones:

```
  DELTA 2   vs THIS               18 disagreements   THIS refuses MORE on 18, FEWER on 0
                                  ALL 18 carry ß or ẞ.  0 do not.
  THIS      vs the fixed-width
              compare restored    18 disagreements   the compare refuses FEWER on 18
  THIS      vs itself without
              the whole-path test  0 disagreements   -- the pre-filter is behaviour-neutral
  DELTA 2   vs the fixed-width
              compare restored     0 disagreements   -- confirming that mutant IS DELTA 2's rule
  main      vs THIS               52 disagreements   THIS refuses MORE on 52, FEWER on 0
                                  26 carry ß/ẞ (this delta); 26 do not (rounds 1 and 2)
```

**Eighteen paths change verdict and every one of them carries the character the
cure is about, in the strict direction. Nothing else moves.**

### CLOSES 2 AND 3 — THE WALLED WRITES (door finding 2, SERIOUS; and the
### `append_log` the DELTA 2 report named OPEN and "not charged"). **BOTH CURED.**

The door's finding 2 is that `pause --repo <a clone behind a wall> --in-flight …
--kind …` rewrites `session/STATE.toml` inside the wall at exit 0. Its section C
is that `pause --repo <the same>` appends a handoff entry inside the wall at exit
0. **Both reproduced, and a third thing beside them that no artifact names.**

**WHAT I FOUND WHILE REPRODUCING FINDING 2.** The door recorded
`status --repo <walled clone>` as refusing at exit 2 and concluded *"this is a
write exposure, not a disclosure one."* **That refusal is incidental.** It comes
from call site one of nine, `guard_path(eng)` at line 828, which opens
`3_Engineering.md`. A clone behind a wall that does not carry that file is read,
believed and echoed back:

```
  status --repo <x>/walls/sheets/clones/platform     DELTA 2  exit 0  REFUSED 0  canary 2  LEAK
     (a minimal clone: session/STATE.toml, session/HANDOFF_LOG.md, README.md, git)
```

on all five walled spellings I drove. **So it is a disclosure exposure as well as
a write one, and whether the wall holds depended on what the walled clone
happened to contain.** Not a regression — `main` and every cure to date behave
identically — and not charged to DELTA 2, which is why I name it here rather than
leaving the door's sentence standing.

**THE ROOT.** `--repo` steers what `--state` defaults to. The comment standing at
line 3028, inherited from round 1, said the opposite:

> *"ONLY the override is guarded: the default is a path this program constructs
> from `repo` and **cannot be steered behind a wall**, and guarding it would add a
> refusal mode that only a clone whose own directory name contains a wall word
> could ever trip."*

`--repo <x>/sheets/clones/platform` steers it, and the second clause describes
exactly the clone I built. **That sentence is replaced by this delta**, not merely
contradicted in a report.

**THE THREE GUARDS, and why each is a separate line rather than one.** Each was
mutant-tested; the matrix below names which witness kills which.

| # | where | what it shuts | reachable how |
|---|---|---|---|
| 1 | `main()` — the DEFAULT state path, not only the override | the state file's READ **and** WRITE, for every subcommand, before the `World` exists | `--repo <walled>` with no `--state` |
| 2 | `append_log` — before `makedirs`, before the open | the handoff log's write, for `pause` **and** `resume` | `--repo <walled>` **with a legitimate `--state`**, which guard 1 does not see |
| 3 | `set_keys` — before the read, before the write | the state file's narrow rewrite, at the one function that opens it for writing | a direct in-process call; the suite already makes them |

Guard 2 is not redundant behind guard 1 and I proved it rather than argued it:
give a **legitimate** `--state` and a walled `--repo`, and the path `main()`
judges is clean while `append_log` still joins the log onto `w.repo`. That shape
is a live bypass of guard 1 and it is witnessed. Guard 3 is unreachable through
the command line once guard 1 stands — I say so plainly — and it is kept because
the brief's requirement is that *the write path* pass the guard, because
`set_keys` is the only function in the file that opens the state file for
writing, and because a guard at the call sites protects the call sites that exist
today while a guard in the function protects the ones a later hand adds. Its
witness drives it directly, which is how it can go red at all.

**THE WALLED-WRITE MATRIX.** Five commands × five spellings × two tools, **a
fresh clone built for every cell** (see deviation 2 — my first harness shared one
build across a row and measured an already-paused file). `STATE.toml` and
`HANDOFF_LOG.md` are the walled clone's own, and both carry the canary.

```
                                       DELTA 2 (staged)                    THIS DELTA
  command            spelling         exit r  L   STATE      LOG        exit r  L   STATE      LOG
  status  --repo     direct /sheets/   0  0  2   untouched  untouched    2  1  0   untouched  untouched
  status  --repo     symlinked comp.   0  0  2   untouched  untouched    2  1  0   untouched  untouched
  status  --repo     case variant      0  0  2   untouched  untouched    2  1  0   untouched  untouched
  status  --repo     Doßier U+00DF     0  0  2   untouched  untouched    2  1  0   untouched  untouched
  status  --repo     İ U+0130          0  0  2   untouched  untouched    2  1  0   untouched  untouched
  verify  --repo     direct /sheets/   2  1  0   untouched  untouched    2  1  0   untouched  untouched
  verify  --repo     symlinked comp.   2  1  0   untouched  untouched    2  1  0   untouched  untouched
  verify  --repo     case variant      2  1  0   untouched  untouched    2  1  0   untouched  untouched
  verify  --repo     Doßier U+00DF     1  0  1   untouched  untouched    2  1  0   untouched  untouched
  verify  --repo     İ U+0130          2  1  0   untouched  untouched    2  1  0   untouched  untouched
  pause   --repo     direct /sheets/   0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause   --repo     symlinked comp.   0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause   --repo     case variant      0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause   --repo     Doßier U+00DF     0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause   --repo     İ U+0130          0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause --in-flight  direct /sheets/   0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause --in-flight  symlinked comp.   0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause --in-flight  case variant      0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause --in-flight  Doßier U+00DF     0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  pause --in-flight  İ U+0130          0  0  0   WRITTEN    WRITTEN      2  1  0   untouched  untouched
  status  --state    direct /sheets/   2  1  0   untouched  untouched    2  1  0   untouched  untouched
  status  --state    symlinked comp.   2  1  0   untouched  untouched    2  1  0   untouched  untouched
  status  --state    case variant      2  1  0   untouched  untouched    2  1  0   untouched  untouched
  status  --state    Doßier U+00DF     0  0  2   untouched  untouched    2  1  0   untouched  untouched
  status  --state    İ U+0130          2  1  0   untouched  untouched    2  1  0   untouched  untouched
```

**Twenty-five walled cells. Under DELTA 2, ten of them WRITE inside the wall and
six echo the canary. Under this delta all twenty-five refuse at exit 2, print
zero canary bytes, and leave both files byte-identical.** Identical, cell for
cell, on Python 3.14.3 and 3.12.14 — I ran the whole matrix twice.

The `--in-flight … --kind landing` rows are the door's finding 2 verbatim; the
`pause --repo` rows without it are its section C; the `status --repo` rows are
what I found beside them. The clone spellings are: the direct one; one whose WALL
COMPONENT is itself a symlink (`<x>/wallsym/sheets -> <x>/realsheets`); the case
variant; a `Doßier_dir` standing over a real `DOSSIER_dir`; and `İdir/SHEETS`
standing over a real `İdir/sheets`.

**And the shape guard 1 does not cover, driven separately:**

```
  pause --repo <walled clone> --state <a LEGITIMATE state file>
     with the append_log guard reverted   exit 0   the walled clone's HANDOFF_LOG APPENDED
     this delta                           exit 2   REFUSED 1   log byte-identical
```

**`resume` writes through `append_log` too** (line 2838 of this delta's file, the
second of its two callers). One guard in the function covers both; a guard at
`cmd_pause` would have covered one.

### THE HUNKS — `tools/session.py`, all four, FULL CONTEXT

Four regions moved and no others: the guard's caseless loop (line 599), the
narrow state rewrite (2388), the log append (2506) and the state path `main()`
builds (3022). The unified-diff hunk headers are dropped and **nothing else is**;
each hunk's before-text occurs exactly once in the staged DELTA 2 file and its
after-text exactly once in this one, machine-counted in D0.1.

```diff
        ~~~ hunk 1 ~~~   (the unified-diff header is dropped here and NOWHERE else; no context line is elided)
     # upper-case in the constant. So do not fold the wall: put the wall's OWN
     # spelling back into the path where a caseless match was found, and ask the
     # filesystem whether that names the same file. Exact on either kind of
     # volume, over-refuses on neither. The parent directory is asked too, so
     # a `pause` writing a file that does not exist YET into `SHEETS/` is
     # refused with the rest.
+    fold = probe.casefold()
     for w in walls:
         folded, n = w.casefold(), len(w)
-        # SCAN POSITIONS IN `probe` ITSELF. The first draft of this took the
-        # index from `probe.lower().find(...)` and spliced it back into `probe`,
-        # which is only sound while lowering preserves length — and it does not:
-        # U+0130 lowers to TWO characters, so one such character anywhere ahead
-        # of the wall word shifted every later index and built a path nobody
-        # meant to test (`İ/SHEETS/sub/f.toml` walked straight through). Never
-        # index one string with an offset found in another.
-        for i in range(len(probe) - n + 1):
-            if probe[i:i + n].casefold() != folded:
-                continue
-            alt = probe[:i] + w + probe[i + n:]
-            if (_same_file(probe, alt)
-                    or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
-                return True
+        # ASK THE WHOLE FOLDED PATH, THEN FIND THE SPELLING THAT ANSWERED. Two
+        # traps live here and the first draft of this loop stepped in both.
+        #   (1) It took the index from `probe.lower().find(...)` and spliced it
+        #       back into `probe` — sound only while folding preserves length,
+        #       and it does not: U+0130 folds to TWO characters, so one such
+        #       character ahead of the wall word shifted every later index and
+        #       built a path nobody meant to test. Never index one string with
+        #       an offset found in another.
+        #   (2) The second draft scanned positions in `probe` itself but still
+        #       compared a slice of FIXED width `n` — and folding does not
+        #       preserve width on the way IN either. `ß` folds to `ss`, so the
+        #       six characters of `Doßier` fold to the seven of `dossier`; no
+        #       7-wide slice ever matched them, and on 2026-09-10 `Doßier…` was
+        #       opened, echoed and rewritten at exit 0 while `DOSSIER…` — THE
+        #       SAME FILE, one inode — was refused. Never assume a fold is
+        #       width-preserving in either direction.
+        # So the wall is tested against the FOLDED path as a whole. That test is
+        # exact and it is the necessary condition: `str.casefold` is
+        # compositional over concatenation (unlike `str.lower`, whose final-sigma
+        # rule is not — measured over U+0000..U+2FFFF on 3.14 and 3.12), so a
+        # slice that folds to the wall implies the wall's fold is in `fold`. When
+        # it is, walk the widths to recover WHICH spelling folded, because the
+        # filesystem question below needs a real substring of `probe` to replace.
+        # Folding never contracts, so `n` is the upper bound and this stays
+        # finite. When it is not, there is nothing to recover and no width can
+        # find one — which is also why the whole-path test goes first: it costs
+        # one fold per path instead of `n` slice-folds per position.
+        if folded not in fold:
+            continue
+        for i in range(len(probe)):
+            for m in range(1, n + 1):
+                if probe[i:i + m].casefold() != folded:
+                    continue
+                alt = probe[:i] + w + probe[i + m:]
+                if (_same_file(probe, alt)
+                        or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
+                    return True
     return False
 
 
 def guard_path(rel):
     """Refuse to open anything behind a §2.2 wall. Called by every reader."""
     # AN ABSOLUTE PATH IS A PLACE ON DISK, SO RESOLVE IT. `abspath` normalises

        ~~~ hunk 2 ~~~   (the unified-diff header is dropped here and NOWHERE else; no context line is elided)
 def set_keys(path, table, want):
     """A NARROW TARGETED REWRITE of named values inside one table, and nothing
     else. There is deliberately NO TOML writer in this file: a round-trip writer
     that dropped comments would destroy the state file's own documentation, and
     that file is mostly documentation. `want` maps key -> the literal TOML text
     to put on the right of the '='. Returns (ok, message)."""
+    # THE STATE FILE IS A PLACE ON DISK TOO, AND THIS IS THE ONLY FUNCTION THAT
+    # OPENS IT FOR WRITING. `--state` is guarded in `main()`, but the DEFAULT
+    # state path is joined onto `--repo`, and `--repo <a clone behind a wall>`
+    # steers it behind one: on 2026-09-10 `pause --repo <x>/sheets/clones/…
+    # --in-flight … --kind landing` REWROTE `session/STATE.toml` inside the wall
+    # at exit 0, and the state file is the very object the `--state` guard exists
+    # to protect. Guarded HERE rather than at the two call sites, so every caller
+    # is covered and no future one can be added without it, and BEFORE the read
+    # as well as the write — a read of a walled file is the disclosure this
+    # program refuses and a write is the founder's law: never open the never-open
+    # set. Same guard, same RuntimeError, same exit 2; it returns the caller's
+    # own string, so a legitimate path is unchanged byte for byte.
+    path = guard_path(path)
     with open(path, "r", encoding="utf-8") as fh:
         lines = fh.read().split("\n")
     start = None
     for i, line in enumerate(lines):
         if line.strip() == "[%s]" % table:
             start = i

        ~~~ hunk 3 ~~~   (the unified-diff header is dropped here and NOWHERE else; no context line is elided)
     entry.append("- open pull requests: %s" % (pr_line if pr_line else _pr_line(w.gh)))
     return entry + list(tail)
 
 
 def append_log(w, entry):
     """Append one entry. Returns (path, wrote, error)."""
-    log = os.path.join(w.repo, HANDOFF_LOG)
+    # A WRITE IS AN OPEN. `read_log` guards its READ of this same file and this
+    # function did not guard its WRITE, so `pause --repo <a clone behind a wall>`
+    # appended a handoff entry INSIDE the wall at exit 0 — by direct spelling, by
+    # symlinked wall component and by case variant — while `status` and `verify`
+    # refused the very same `--repo`. One flag, walled for two subcommands and
+    # open for a third, is not a wall. The founder's law is that the never-open
+    # set is never opened, and `open(..., "a")` opens. Guarded before `makedirs`,
+    # so a walled directory is not created either, and before the header this
+    # function writes on a first append. `cmd_resume` writes through here too.
+    log = guard_path(os.path.join(w.repo, HANDOFF_LOG))
     text = "\n".join(entry) + "\n"
     try:
         os.makedirs(os.path.dirname(log), exist_ok=True)
         new = not os.path.exists(log)
         with open(log, "a", encoding="utf-8") as fh:
             if new:

        ~~~ hunk 4 ~~~   (the unified-diff header is dropped here and NOWHERE else; no context line is elided)
         # `--state sheets/<file>` OPENED a file behind a §2.2 wall, echoed its
         # contents back to stdout inside a parse error, and would have written a
         # declaration into it on `pause`. Reproduced with a decoy on 2026-09-10.
         # Guarded HERE, before the World exists, so the refusal precedes the open
         # rather than following it; the RuntimeError it raises is the same one
         # every other wall refusal in this file raises, caught below, exit 2.
-        # ONLY the override is guarded: the default is a path this program
-        # constructs from `repo` and cannot be steered behind a wall, and guarding
-        # it would add a refusal mode that only a clone whose own directory name
-        # contains a wall word could ever trip.
-        state = (guard_path(os.path.abspath(os.path.expanduser(args.state))) if args.state
-                 else os.path.join(repo, "session", "STATE.toml"))
+        # BOTH SPELLINGS OF THE STATE PATH ARE GUARDED, NOT ONLY THE OVERRIDE.
+        # The sentence that stood here said the default "cannot be steered behind
+        # a wall" and called the clone that could trip it hypothetical. It is not
+        # hypothetical: `--repo <x>/sheets/clones/platform` steers the default
+        # straight behind a wall, and on 2026-09-10 `pause --repo <a walled clone>
+        # --in-flight ... --kind landing` REWROTE that clone's `session/STATE.toml`
+        # at exit 0, while `status --repo` the same clone READ it and echoed a
+        # decoy back on stdout. The state file is the object this guard exists to
+        # protect and the flag that names it does not change that. Guarding the
+        # default costs a legitimate run nothing — `guard_path` returns the
+        # caller's own string object — and it puts the refusal before EVERY read
+        # and EVERY write of the state file, under whichever flag it was named.
+        state = guard_path(os.path.abspath(os.path.expanduser(args.state)) if args.state
+                           else os.path.join(repo, "session", "STATE.toml"))
         w = World(repo, work, state, harness=args.harness)
         return args.fn(w, args)
     except BrokenPipeError:
         return 0
     except RuntimeError as exc:      # a wall refusal from guard_path
         print(str(exc), file=sys.stderr)
```

**Why this is the whole change, and why it is minimal.** Hunk 1 keeps DELTA 2's
match semantics position for position and adds two things: one line that folds
the path once, and one `range` that walks the widths. Nothing is deleted from the
rule, no wall is touched, no call site moves. Hunks 2, 3 and 4 are one
`guard_path` call each, placed at the earliest point on each write path;
`guard_path` returns the caller's own string object, so a legitimate path is
unchanged byte for byte and the parity below has the precondition it needs. The
comment DELTA 2 inherited from round 1 — the one the door quoted as refuted — is
replaced by hunk 4 rather than left standing beside a report that contradicts it.

### THE WITNESS INSERT — one contiguous 229-line block, published whole

Appended to `TestTheStateOverrideIsBehindTheSameWall`, house markers kept, at the
end of that class and before `TestTheSelfTestDoesNotHideALiveFailure`. Proved to
be one insertion by opcode rather than by eye (D0.1). Ten new cases, two of them
GUARDs that exist to go red if the cure ever over-refuses.

| # | case | kind | red against `main` | red against the STAGED package |
|---|---|---|---|---|
| 10 | `test_a_fold_that_widens_on_the_way_in_is_still_the_same_wall` | WITNESS | RED | **RED** |
| 11 | `test_a_widening_fold_inside_a_longer_component_is_still_the_substring_wall` | WITNESS | RED | **RED** |
| 12 | `test_a_long_s_spelling_of_a_wall_directory_is_that_wall` | WITNESS | RED | green (DELTA 2 already refuses it; the case fixes the DECISION) |
| 13 | `test_a_fold_that_names_no_wall_is_not_refused` | GUARD | green | green (it must never go red) |
| 14 | `test_pause_into_a_clone_behind_a_wall_appends_no_handoff_entry` | WITNESS | RED | **RED** |
| 15 | `test_pause_into_a_clone_behind_a_wall_rewrites_no_state_file` | WITNESS | RED | **RED** |
| 16 | `test_status_over_a_clone_behind_a_wall_echoes_nothing_from_it` | WITNESS | RED | **RED** |
| 17 | `test_the_default_state_path_of_an_ordinary_repository_still_resolves` | GUARD | green | green (it must never go red) |
| 18 | `test_pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override` | WITNESS | RED | **RED** |
| 19 | `test_the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it` | WITNESS | RED | **RED** |

**Seven of the ten are red against the package this delta amends** — not merely
against `main` — and eight against `main`. The three that are not are named as
such above rather than counted as if they were new coverage.

Every case that can invent a refusal asserts the trade-off **both ways**, the way
DELTA 1's case 2 and DELTA 2's case 9 do: it MEASURES the volume by writing one
spelling and reading the other, requires a refusal where the two spellings are
one file, and requires **no** refusal where they are two — so none of them can go
red on the case-sensitive volume CI runs on by inventing a wall nobody asked for.
The fold probe is a new helper because the ASCII one does not answer the
question: a volume that folds `A`/`a` need not fold `ß`/`ss`. Measured on this
volume, all three fold:

```
  write 'Straße853.tmp'  -> 'STRASSE853.tmp' exists : True
  write 'ſheet853.tmp'   -> 'sheet853.tmp'   exists : True
  write 'Doßier853.tmp'  -> 'DOSSIER853.tmp' exists : True
  stat: Doßier_853.toml and DOSSIER_853.toml are ONE file; listdir shows only DOSSIER_853.toml
```

```python

    # ── THE FOLD IS NOT WIDTH-PRESERVING ON THE WAY IN EITHER ──────────────
    # The cure above removed the index arithmetic and left the other half of the
    # same trap standing: it compared a slice of FIXED width `n` against a wall
    # of length `n`. Folding does not preserve width in either direction. `ß`
    # folds to `ss`, so the SIX characters of `Doßier` fold to the SEVEN of
    # `dossier`; no seven-wide slice ever matched them, and on 2026-09-10 an
    # independent door opened, echoed and REWROTE — at exit 0 — the very file
    # that the exact spelling `DOSSIER_…` was refused for. One inode, two
    # spellings, two answers. The wall is now tested against the FOLDED path as
    # a whole, and the widths are walked only to recover which spelling answered.

    def _one_file_under_two_spellings(self, d, a, b):
        """Does THIS volume fold two spellings onto one file? MEASURED, by
        writing one and reading the other. `_one_file_under_two_cases` asks the
        same question about ASCII case; this asks it about any pair, because a
        volume that folds `A`/`a` need not fold `ß`/`ss`, and what is correct
        here is decided by the volume rather than by the operating system."""
        pa, pb = os.path.join(d, a), os.path.join(d, b)
        write(pa, "x")
        try:
            return os.path.exists(pb)
        finally:
            os.remove(pa)

    # WITNESS
    def test_a_fold_that_widens_on_the_way_in_is_still_the_same_wall(self):
        """`Doßier…` (U+00DF) and `DoẞIER…` (U+1E9E) both fold to `dossier`, and
        both are one file with `DOSSIER…` on a volume that folds them. Asserted
        BOTH ways for the same reason the case witness is: where the volume does
        not fold them they are a genuinely different file that no wall covers,
        and inventing a refusal there is the over-refusal this design refuses."""
        d = os.path.join(self.repo, "evidence")
        self.put("evidence/DOSSIER_notes.toml", self._decoy_state())
        folds = self._one_file_under_two_spellings(d, "Straße853.tmp",
                                                   "STRASSE853.tmp")
        for spelling in ("Doßier_notes.toml", "DoẞIER_notes.toml",
                         "doßier_notes.toml"):
            p = os.path.join(d, spelling)
            rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
            self.assertNotIn(self.CANARY, out + err,
                             "a fold that widens carried content out from behind "
                             "a §2.2 wall: " + spelling)
            if folds:
                self.assertIn("REFUSED", err, spelling + " IS DOSSIER… on this volume")
                self.assertEqual(rc, 2, spelling)
            else:
                self.assertNotIn("REFUSED", err,
                                 spelling + " is a different file on this volume; "
                                 "the wall does not cover it")

    # WITNESS — the substring wall is a SUBSTRING wall, and a fold does not
    # change that. `Doßiers-notes/` folds to `dossiers-notes`, which contains
    # `dossier`, so by the same contract that refuses `DOSSIER_notes.toml` it is
    # refused too. Recorded as a witness rather than left implicit, because the
    # width walk is what makes the substring case work at a non-`n` width.
    def test_a_widening_fold_inside_a_longer_component_is_still_the_substring_wall(self):
        d = os.path.join(self.repo, "notes")
        os.makedirs(os.path.join(d, "DOSSIERs-notes"))
        write(os.path.join(d, "DOSSIERs-notes", "s.toml"), self._decoy_state())
        p = os.path.join(d, "Doßiers-notes", "s.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        self.assertNotIn(self.CANARY, out + err)
        if self._one_file_under_two_spellings(d, "Straße853.tmp", "STRASSE853.tmp"):
            self.assertIn("REFUSED", err)
            self.assertEqual(rc, 2)

    # WITNESS — U+017F LATIN SMALL LETTER LONG S folds to `s`, so `ſheets` folds
    # to `sheets`. THE DECISION, taken by the contract and not by taste: this
    # guard's rule is that a place is behind a wall if either the name you gave
    # it or the name it really has is behind one, and a spelling that names the
    # SAME DIRECTORY as `sheets/` names that wall. So `/ſheets/` IS a wall
    # wherever the volume folds it onto `/sheets/`, and is not one where the
    # volume keeps them apart — the identical trade-off the ASCII case witness
    # makes, and it needs no new rule. This fold is width-preserving, so the
    # compare it defeats is not the width one; it is here to fix the decision in
    # a case rather than leave it to the next reader's judgement.
    def test_a_long_s_spelling_of_a_wall_directory_is_that_wall(self):
        self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        p = os.path.join(self.repo, "ſheets", "DECOY_STATE.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        self.assertNotIn(self.CANARY, out + err)
        if self._one_file_under_two_spellings(self.repo, "ſheet853.tmp",
                                              "sheet853.tmp"):
            self.assertIn("REFUSED", err, "ſheets/ IS sheets/ on this volume")
            self.assertEqual(rc, 2)
        else:
            self.assertNotIn("REFUSED", err,
                             "ſheets/ is a different directory on this volume")

    # WITNESS — THE OTHER HALF, and the half a widening cure would fail. Folding
    # the whole path and refusing on a fold match ALONE would refuse these: they
    # carry the same exotic characters and name no wall at all. A wall may only
    # ever be strengthened, but it may not be widened onto paths no wall covers.
    def test_a_fold_that_names_no_wall_is_not_refused(self):
        for rel in ("Straße853/STATE.toml", "ſheetmusic/STATE.toml",
                    "spreadsheets/STATE.toml", "İdir/plain/STATE.toml"):
            p = self.put(rel, read(self.statefile))
            rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
            self.assertNotIn("REFUSED", err, rel)
            self.assertEqual(rc, 0, rel)

    # ── THE TWO WALLED WRITES THAT `--state` NEVER GUARDED ─────────────────
    # `--repo` steers what `--state` defaults to. `pause --repo <a clone behind a
    # wall>` appended a handoff entry INSIDE the wall and rewrote that clone's
    # own `session/STATE.toml`, both at exit 0, while `status` and `verify`
    # refused the very same flag — and `status` refused it only incidentally,
    # through a file it happens to open, so a clone without that file was read
    # and echoed back too. One flag walled for two subcommands and open for a
    # third is not a wall. The founder's law is that the never-open set is never
    # opened, and `open(…, "a")` and `open(…, "w")` both open.

    def _clone_behind_a_wall(self, wall="sheets"):
        """A real, committed clone whose PARENT is a §2.2 wall, whose state file
        and handoff log carry nothing but the canary. Returns (spelling, path)."""
        clone = make_repo(os.path.join(self.tmp, wall), "platform")
        write(os.path.join(clone, "session", "STATE.toml"), self._decoy_state())
        write(os.path.join(clone, session.HANDOFF_LOG),
              "# HANDOFF LOG\n\n## 2026-09-01T09:00:00+0530 · x · pause\n\n- %s\n"
              % self.CANARY)
        git(clone, "add", "-A")
        git(clone, "commit", "-qm", "decoy")
        return clone

    def _spellings_of(self, clone):
        """The same clone under three names: the direct one, one whose WALL
        COMPONENT is a symlink, and the case variant — the last only where the
        volume folds case, because elsewhere it is a path that does not exist."""
        out = [("direct", clone)]
        real = os.path.join(self.tmp, "realsheets")
        os.makedirs(real)
        os.rename(clone, os.path.join(real, "platform"))
        os.makedirs(os.path.join(self.tmp, "wallsym"))
        os.symlink(real, os.path.join(self.tmp, "wallsym", "sheets"))
        os.symlink(os.path.join(real, "platform"), clone)
        out.append(("symlinked wall component",
                    os.path.join(self.tmp, "wallsym", "sheets", "platform")))
        if self._one_file_under_two_cases(self.tmp):
            out.append(("case variant", os.path.join(self.tmp, "SHEETS", "platform")))
        return out

    # WITNESS
    def test_pause_into_a_clone_behind_a_wall_appends_no_handoff_entry(self):
        clone = self._clone_behind_a_wall()
        log = os.path.join(clone, session.HANDOFF_LOG)
        for name, spelling in self._spellings_of(clone):
            before = read(log)
            rc, out, err = self.run_tool("pause", "--repo", spelling, "--note", "x",
                                         "--no-open-pr", "--harness", "aider")
            self.assertEqual(rc, 2, name)
            self.assertIn("REFUSED", err, name)
            self.assertNotIn(self.CANARY, out + err, name)
            self.assertEqual(read(log), before,
                             "it appended a handoff entry inside a §2.2 wall: " + name)

    # WITNESS — the second walled write, and the one the `--state` guard exists
    # for: `--in-flight … --kind landing` rewrites four values in the clone's own
    # state file. `--repo` reached it where `--state` could not have.
    def test_pause_into_a_clone_behind_a_wall_rewrites_no_state_file(self):
        clone = self._clone_behind_a_wall()
        state = os.path.join(clone, "session", "STATE.toml")
        for name, spelling in self._spellings_of(clone):
            before = read(state)
            rc, out, err = self.run_tool("pause", "--repo", spelling, "--note", "x",
                                         "--no-open-pr", "--harness", "aider",
                                         "--in-flight", "a landing", "--kind", "landing")
            self.assertEqual(rc, 2, name)
            self.assertIn("REFUSED", err, name)
            self.assertNotIn(self.CANARY, out + err, name)
            self.assertEqual(read(state), before,
                             "it rewrote a state file inside a §2.2 wall: " + name)

    # WITNESS — and the READ that came with it. `status --repo <a walled clone>`
    # was refused only because `verify_rows` opens `3_Engineering.md` and that
    # open is guarded; a clone WITHOUT that file was read, believed and echoed
    # back at exit 0. The guard now sits on the state path itself, so what the
    # clone happens to contain no longer decides whether the wall holds.
    def test_status_over_a_clone_behind_a_wall_echoes_nothing_from_it(self):
        clone = self._clone_behind_a_wall()
        for name, spelling in self._spellings_of(clone):
            rc, out, err = self.run_tool("status", "--repo", spelling)
            self.assertNotIn(self.CANARY, out + err,
                             "a clone behind a §2.2 wall was read and echoed: " + name)
            self.assertIn("REFUSED", err, name)
            self.assertEqual(rc, 2, name)

    # GUARD — the guard above may not reach a legitimate repository. The default
    # state path is now judged on EVERY run, so this is the case that would go
    # red if that judgement ever refused an ordinary tree.
    def test_the_default_state_path_of_an_ordinary_repository_still_resolves(self):
        for cmd in ("status", "verify", "doctor", "docket"):
            rc, out, err = self.run_tool(cmd, "--repo", self.repo)
            self.assertNotIn("REFUSED", err, cmd)

    # WITNESS — THE SHAPE THE STATE-PATH GUARD DOES NOT COVER, and the reason
    # the log's own guard is not redundant. Give a LEGITIMATE `--state` and a
    # walled `--repo` and the state path this program judges is clean, so the
    # judgement in `main()` passes — while `append_log` still joins the log onto
    # `w.repo` and writes it inside the wall. The guard has to sit on the write.
    def test_pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override(self):
        clone = self._clone_behind_a_wall()
        log = os.path.join(clone, session.HANDOFF_LOG)
        clean = os.path.join(self.tmp, "elsewhere", "STATE.toml")
        os.makedirs(os.path.dirname(clean))
        write(clean, read(self.statefile))
        before = read(log)
        rc, out, err = self.run_tool("pause", "--repo", clone, "--state", clean,
                                     "--note", "x", "--no-open-pr", "--harness", "aider")
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertEqual(read(log), before,
                         "a clean --state let a walled --repo be appended to")
        self.assertEqual(read(clean), read(self.statefile),
                         "the legitimate state file was written after the refusal")

    # WITNESS — and the same for the state rewrite itself. `set_keys` is the one
    # function in this file that opens the state file for WRITING, and the suite
    # already drives it directly. A guard at the call site protects the call
    # sites that exist today; a guard in the function protects the ones a later
    # hand adds. It must refuse before the READ as well, because this function
    # reads the whole file before it rewrites four values of it.
    def test_the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it(self):
        walled = self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        before = read(walled)
        with self.assertRaises(RuntimeError) as caught:
            session.set_in_flight(walled, "landing", "x")
        self.assertIn("REFUSED", str(caught.exception))
        self.assertEqual(read(walled), before,
                         "the narrow rewrite wrote into a file behind a §2.2 wall")
```

### THE WITNESS COUNTS — 145 → 155, both interpreters, both documented spellings

Four trees, each a wall-free clone of `main` (`git archive`-equivalent with the
walled paths deleted and the deletion committed, so the tree is clean), with the
tool and the suite swapped in. **`Ran N`, then the verdict. Never `-k`.**

```
                                                     3.14.3               3.12.14
  main alone (main's tool, main's suite)        116 tests  OK         116 tests  OK
  DELTA 2 alone (the staged package)            145 tests  OK         145 tests  OK
  main's tool + THIS witness file               155  FAILED(25, e6)   155  FAILED(25, e6)
  the STAGED package + THIS witness file        155  FAILED(7)        155  FAILED(7)
  this delta                                    155  OK               155  OK
  this delta's tool + MAIN's 116 suite          116  OK               116  OK
```

**145 → 155.** `FAILED(7)` against the package this delta amends is exactly the
seven cases named RED in the table above and nothing else — red against the
CURRENT package, not merely against `main`. The `25` failures against `main`'s
tool are the door's `17` plus eight of mine; the `6` errors are the door's `6`,
untouched. **The red sets on 3.14 and 3.12 are identical case for case, not
merely equal in count** (`diff` clean on every row). **None of DELTA 2's three
cases, none of DELTA 1's six and none of round 1's four regressed: the only reds
anywhere are the seven above.** `main`'s own 116 pass against this delta's tool
on both interpreters, so nothing `main` asserted about this program is broken.

Run against **the files as they now stand in the package**, by both spellings the
file's own header documents:

```
  python3    (3.14.3)  python3 packages/spine/tests/test_session_tool.py            Ran 155  OK
  python3.12 (3.12.14) python3 packages/spine/tests/test_session_tool.py            Ran 155  OK
  python3    (3.14.3)  python3 -m unittest packages.spine.tests.test_session_tool   Ran 155  OK
  python3.12 (3.12.14) python3 -m unittest packages.spine.tests.test_session_tool   Ran 155  OK
```

### THE MUTANT MATRIX — every line of the cure has a witness that kills it, except one that cannot have one

Six single reversions of this delta, each built by replacing exactly one region
of the cured file and asserting the before-text occurred exactly once. The whole
155-case suite run against each, on both interpreters.

| mutant | what it reverts | verdict | **killed by** |
|---|---|---|---|
| **M1** | the width walk → DELTA 2's FIXED-width compare | FAILED(2) | `…a_fold_that_widens_on_the_way_in_is_still_the_same_wall`, `…a_widening_fold_inside_a_longer_component_is_still_the_substring_wall` |
| **M2** | the whole-folded-path test (the pre-filter) | **OK** | **nothing — see below** |
| **M3** | the `append_log` guard | FAILED(1) | `…pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override` |
| **M4** | the `set_keys` guard | FAILED(1) | `…the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it` |
| **M5** | the default state path guard in `main()` | FAILED(1) | `…status_over_a_clone_behind_a_wall_echoes_nothing_from_it` |
| **M6** | everything (= the staged DELTA 2 tool) | FAILED(7) | all seven |

**Identical, mutant for mutant and case for case, on 3.14.3 and 3.12.14.**

**M2 is killed by nothing and that is the correct result, not a gap.** The
pre-filter is a **cost** guard, not a rule: it can only skip work that would have
found nothing, because a slice folding to the wall implies the wall's fold is in
the whole fold. Two measurements stand in for the witness it cannot have — the
3 238-path differential sweep above (**0** disagreements between this delta and
M2, in either direction) and the cost table in CLOSE 1 (an ordinary path: 1.8 ms
against 125.5 ms for 200 calls). **A line no test can kill is a line I have to
justify twice, and those are the two justifications.** M5 is killed only by the
`status` case and not by the two `pause` cases — correctly: with M5 alone, the
`append_log` guard still refuses those pauses, which is the layering working
rather than a redundancy.

### THE EIGHT LEGITIMATE SPELLINGS — BYTE PARITY

One committed tree, **never re-committed** (a rebuild would change the commit sha
and manufacture a fourth volatile field — the trap DELTA 2's maker disclosed);
`git checkout -- .` between every run, which is the only reset needed because
`session/` is the only thing these commands write. Eight spellings × twelve
subcommands = **96 cells**, each run twice, **192 runs per comparison**.

**This delta beside the package it amends — the comparison that isolates MY
change:**

```
                                               3.14.3          3.12.14
  cells that GENUINELY differ                     0                0
  cells byte-identical                           65               64
  cells identical after the volatile fields      31               32
  exits identical                              96/96            96/96
  occurrences of REFUSED: in 192 runs              0                0
```

**Zero cells genuinely differ, on either interpreter. This delta changes nothing
a legitimate hand can see.** The cells that are not raw-byte-identical are
`resume` and `verify --selftest` (prose and `--json`) — the two commands that
carry a run timestamp — and the difference in each is the three volatile fields
DELTA 1, DELTA 2 and the door all name and no others: the `mkdtemp` name
(`session-selftest-…`), the run's own second-resolution timestamp, and
`hours_since` at full float precision.

**And beside `main` itself:**

```
                                               3.14.3          3.12.14
  cells byte-identical                           64               64
  cells that differ                              32               32
  occurrences of REFUSED: in 192 runs              0                0
```

The 64 byte-identical cells are **exactly** the eight subcommands this landing
does not change — `status`, `verify`, `doctor`, `docket`, each in prose and
`--json` — across all eight spellings. The 32 that differ are **exactly**
`resume` and `verify --selftest`, prose and `--json`, across all eight: the
staleness banner and the self-test exit code, which are **round 1's own two
cures and MUST differ**. `diff` clean: 3.14 and 3.12 name the same 32 cells.

The eight spellings, all of them: default · in-repo absolute · in-repo relative ·
outside the repository · `~` expansion · a missing state file · through a
symlinked repo path · `./`-prefixed. **`REFUSED:` occurs 0 times in all 768
runs across the four comparisons.**

### THE CONSTANTS, AND THE GUARD'S OWN CONTRACT

Compared as whole source blocks against `main`'s file, not by eye:

```
  SEALED (14 lines)          main == THIS: True     DELTA 2 == THIS: True
  NEVER_OPEN                 main == THIS: True     DELTA 2 == THIS: True
  NEVER_OPEN_SUBSTR          main == THIS: True     DELTA 2 == THIS: True
  HANDOFF_LOG                main == THIS: True     DELTA 2 == THIS: True
  LOG_ENTRY_MAX_LINES = 60   main == THIS: True     DELTA 2 == THIS: True
  LOG_TYPES                  main == THIS: False    DELTA 2 == THIS: True   <- round 1's cure, untouched here
```

`LOG_ENTRY_MAX_LINES` occurs 4 times in DELTA 2's file and 4 in this one;
`hours_since`, `is_newest`, `entries_since`, `kinds_since` and `selftest` all
occur the same number of times in both. **`SEALED`, `NEVER_OPEN` and
`NEVER_OPEN_SUBSTR` are byte-identical to `main`'s: this landing does not change
the walls.**

Driven rather than only read — **`verify --selftest`, on one tree, three tools:**

```
                       main   DELTA 2   THIS
  verify                 1       1       1
  verify --selftest      0 ✗     1       1      <- round 1's defect, and its cure, intact
```

**The staleness banner**, over a stale pause in a log I wrote in scratch (a pause
of 2026-09-01, then a resume, then a landing):

```
  STALE — WHAT FOLLOWS IS NOT THE NEWEST ENTRY IN THIS LOG. 2 entries (1
  resume, 1 landing) have been recorded after it, and 231.4 hours have
  passed since its own timestamp (9.6 days). The newest entry is
  `2026-09-03T09:00:00+0530 · claude-code · landing`. Read that one whole
  before you act on anything below — this is a pause, not the last thing
  that happened.
```

— how many, of what type, how long ago, and above the entry it is about. The
`--json` twin carries it at `.handoff_log.stale`:
`{"is_newest": false, "entries_since": 2, "kinds_since": "1 resume, 1 landing", "hours_since": 231.43953635555556, …}`.
**The absent checkpoint still shouts:** with the log removed, `resume` prints
*"NO PAUSE HAS EVER BEEN RECORDED IN THIS TREE"*.

**The guard's own contract, driven directly** — the door's D4.4 table, reproduced
cell for cell, unchanged by this delta:

```
                                        main       DELTA 2    THIS
  abs path with an embedded NUL         returns it  REFUSED    REFUSED
  RELATIVE path with an embedded NUL    returns it  returns it returns it
  a symlink loop                        returns it  returns it returns it
  the empty string / a git pathspec     returns it  returns it returns it
  trailing `/.` on a wall directory     REFUSED     REFUSED    REFUSED
  returned IS the caller's own object   11 of 11    11 of 11   11 of 11
```

**`guard_path` still returns the caller's own string object on every non-refusing
input**, which is the precondition the byte parity above needs and the reason
three new call sites cost a legitimate run nothing.

### CLOSE 4 — `.envrc` (door finding 4, MINOR). **RECORDED, NOT CHANGED.**

The rule is not changed and must not be. **For the banner's disclosure list, in
one sentence: the `.env` rule is a SUBSTRING rule, so any path containing `.env`
is refused — `.envrc` included, and `.env.example`, and `my.environment`.**
Measured through `guard_path` directly, so `main`'s own rule is visible beside
the cures rather than hidden behind the fact that `main` never guarded `--state`:

```
                          main      DELTA 2   THIS
  notes/.envrc            REFUSE    REFUSE    REFUSE
  notes/.env.example      REFUSE    REFUSE    REFUSE
  notes/my.environment    REFUSE    REFUSE    REFUSE
  notes/envelope.toml     allow     allow     allow
```

`main`'s own `NEVER_OPEN_SUBSTR` holds `".env"`; this is that constant reaching a
surface round 1 gave it, not a widening by any delta. `NEVER_OPEN`,
`NEVER_OPEN_SUBSTR` and `SEALED` are **byte-identical to `main`'s** — checked as
whole source blocks, not by eye (below).

### CLOSE 5 — DOOR FINDINGS 5 AND 6 (NITs).

**Finding 5 — the trailing `/.`, and the bare wall directory. Nothing to cure;
recorded.** Re-driven on all three tools:

```
                            main      DELTA 2   THIS
  <x>/sheets/               REFUSE    REFUSE    REFUSE
  <x>/sheets/.              REFUSE    REFUSE    REFUSE
  <x>/sheets                allow     allow     allow      <- the door's sibling
  <x>/sheets/sub/f.toml     REFUSE    REFUSE    REFUSE
  <x>/sheets/sub/./f.toml   REFUSE    REFUSE    REFUSE
```

The trailing `/.` was cured by DELTA 2 and stays cured. The bare `<x>/sheets` is
allowed by `main` and by every cure: the walls in `NEVER_OPEN` carry a trailing
slash **by design**, so the wall directory named bare is not itself walled.
**Curing that would change a wall constant, and this landing does not change the
walls** — it is harmless here (a directory cannot be opened as a state file, and
every caller that joins a filename onto it is refused at the joined path) and it
is unchanged from `main`, so nobody should report it as new.

**Finding 6 — the refusal sentence does not say which branch refused. NOT cured,
and the reason is not that it is hard.** It is not a one-line change: the
sentence is raised at two sites and `_walled` would have to return the wall it
matched rather than a boolean. What decides it is blast radius. The sentence is
the public face of every refusal this program makes; changing it changes the text
of every walled refusal in all three door rounds' tables, in a landing whose
stated invariant is byte-parity, to buy a hand a hint on a path that is refused
either way. **It belongs in the landing that revisits the wall constants — where
the over-broad `.env` substring rule of finding 4 also belongs — not in this
one.** Carried forward, unclaimed, third round running.

### PACKAGE HYGIENE

```
  regular files: 4    symlinks: 0    __pycache__: 0    *.pyc: 0    dotfiles: 0
  pkg/START_HERE.md · pkg/exchange/THE_HANDOFF.md · pkg/tools/session.py
  pkg/packages/spine/tests/test_session_tool.py
```

Nothing in this delta was ever imported from the package in place: every run used
a copy in my own scratch, and the two files were written into the package only at
the end, by the same script that produced the copies — proved by `cmp`, both
IDENTICAL. Re-checked after the last measurement: **0** `__pycache__` anywhere
under `build/cure/pkg`.

### SCREENING

Neither package file gained an at-sign: the 229-line witness insert contains
**0**, so `spine.pii.addresses_a_person` reads the same on the suite as before.
**This section contains 0 at-signs**, so it reads `False` on it and
`non_fictional_pii` reads `[]`. The four package files were screened against the
26 string constants I could read out of `main`'s `packages/spine/tests/
test_corpus.py` with `ast.literal_eval` — `FICTIONAL_KEY`, `ABSENT_MIGRATED`,
`COVERED` and the two leak canaries — **without printing any of them**:
`FICTIONAL_KEY`, `_LEAK_EMAIL`, `_LEAK_PHONE` and `ABSENT_MIGRATED` produce
**0** hits in all four files. **DELTA 2's report says it read "the retired claim
strings" from that file; I could find no constant of that name there** — the
names it does carry are the six above — so my screen is against those, and I say
which rather than claiming the same screen.

### DEVIATIONS AND TRAPS, DISCLOSED

1. **My first walled-write harness could not have failed the way I read it.** It
   built the five walled clones once per COMMAND rather than once per CELL, so
   the case-variant cell ran against a clone the direct cell had already paused —
   and reported `STATE.toml untouched` for a write that had simply already
   happened. Caught by driving that one cell alone, where it wrote. **The matrix
   in this section is the re-measured one, built fresh per cell; the first is not
   in this report.** A vector that cannot go non-zero is not evidence.
2. **My first `main`-vs-this-delta parity run on 3.12 reported one extra
   differing cell** (`./-prefixed`, `verify`) that 3.14 did not. It was run
   alongside two other parity jobs. Re-driven alone, that cell is byte-identical
   and the whole run comes out `64 of 96`, naming exactly the same 32 cells as
   3.14. **The numbers above are the re-measured ones.** I did not explain the
   first away; I re-took it.
3. **My first read of the `--json` staleness payload looked for `stale` at the
   top level and reported `None`.** It is at `.handoff_log.stale`. My harness was
   wrong, not the tool; the payload above is the real one.
4. **I deleted every walled path from my scratch clone before running anything**
   and committed the deletion, so the tree was clean for `pause` and no real
   walled byte could be read even by accident. Every tree in every comparison got
   the identical treatment.
5. **My first witness trees were two files deep** (`tools/session.py` plus the
   suite) and `main` alone measured `Ran 116 FAILED(2)` there, because two cases
   need the real tree. Rebuilt on a full wall-free clone, `main` alone is
   `Ran 116 OK` — the door's own number. **Every matrix in this section is from
   the full trees.**
6. **I did not build a case-sensitive volume for this round.** DELTA 2 did, and
   its result stands: cases 7 and 8 are filesystem-independent and case 9 takes
   its no-refusal branch there. My three volume-conditional new cases are written
   to the same pattern and take the same branch, but **I did not run them on a
   case-sensitive volume and I do not claim to have.** What I did instead is prove
   by sweep that this delta refuses more than DELTA 2 on 18 paths and fewer on
   0 — so no case that was green there can go red here by over-refusal.
7. **`cur/d2.py`, `cur/d3.py`, `mainpkg/session.py` and the six mutants exist only
   in my scratch.** None is part of the package. `mainpkg/session.py` hashes to
   `f9e25724…`, the door's own value for `main`.
8. **`build/cure/work/` still carries earlier makers' `__pycache__` trees.** None
   is mine; I opened no other agent's directory.

### WHAT THIS DELTA DOES NOT COVER

Carried forward, unclaimed, and still true: `--work` is unguarded (round 1's
finding 5); `--repo` **itself** is still not guarded — this delta guards the state
path, the log and the narrow rewrite that `--repo` steers, and every read that
goes through `guard_path`, but the git subprocesses still run with `cwd` inside a
walled clone; the hard link into a wall is allowed by every tool (inode
identical); a not-yet-existing leaf whose own name case-varies a substring wall is
allowed; the check-to-use race; Windows; and the refusal sentence that does not
say which branch refused. **For the banner's disclosure list, the two sentences
this delta adds: (a) `pause --repo <a clone behind a wall>` no longer writes
inside the wall — it refuses at exit 2, as `status` and `verify` already did, and
`status` now refuses it for a reason that does not depend on what the clone
contains; (b) the `.env` wall is a SUBSTRING rule, so any path containing `.env`
is refused, `.envrc` included.**

### THE OBJECT AT THE END

* The founder's checkout: `git status --porcelain` → **0 lines**, `rev-parse HEAD`
  and `rev-parse main` → **`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`**, before
  and after. Only `status`, `rev-parse` and `show` were run in it, all read-only;
  every tree I measured came from a copy of the cold clone, purged first.
* Never opened at any point: `sheets/*`, `exchange/founder-lane/*`,
  `exchange/sealed-lane/*`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`, or
  `~/Work/Libration Docs`. Every wall test used a decoy I created holding nothing
  but `DECOY-CANARY-853-NOT-REAL-CONTENT`.
* No secret, token or person-datum is printed anywhere above. No model call, no
  GitHub post.
* `SPINE_TEST_WORKER=853`, mine alone. No container was started and none was
  removed.
* My scratch directory is removed.

*Every number in this section is one I produced, with the command that produced
it. Where a measurement of mine contradicted my own first attempt — the shared
build that hid a write, the contended parity cell, the payload I read at the
wrong nesting level, the trees too thin to run `main` green — the measurement is
what is written down, and the first attempt is named rather than quietly
replaced.*

## DELTA 4 — 2026-09-11 01:22 IST

*Maker: **Claude Fable 5.1**, effort: maximum. Worker id **853**, mine alone; no
container started, none removed. I made this delta and I did not door it. Scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/amaker3/`, removed at the
end. Interpreters: **Python 3.14.3** and **3.12.14**, every run on both. Small
delta: it closes the code door's DELTA ROUND 3 finding 1 (MINOR) with one witness,
corrects one published count of mine, and records its finding 2.*

### D4.0 — DIGESTS

| path | before | after | state |
|---|---|---|---|
| `tools/session.py` | `2019d45a…6fad0b8b` | `2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b` | **UNCHANGED — no code moved in this delta** |
| `packages/spine/tests/test_session_tool.py` | `d5919bac…255adc7a` | **`ade0af585421f6be2a7674e1242122f13cb1cbf3285cefa6dadd1315d8ef8c5c`** | **CHANGED** |
| `START_HERE.md` | — | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | **untouched — matches all four doored rounds** |
| `exchange/THE_HANDOFF.md` | — | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | **untouched — matches all four doored rounds** |

**`tools/session.py` does not move.** `SEALED`, `NEVER_OPEN` and
`NEVER_OPEN_SUBSTR` are therefore byte-identical to `main`'s by construction, as
are `LOG_TYPES`, the 60-line cap, the staleness banner and `--selftest`. One
contiguous insert in the suite, proved by opcode rather than by eye:

```
  non-equal opcodes vs the DELTA 3 suite: [('insert', 2364, 2364, 2364, 2443)]   <- ONE, and it is an insert
  suite  +79 −0        cumulative against main: tools/session.py +257 −10, suite +808 −0
```

### D4.1 — SUPERSEDED IN PLACE: the DELTA 3 hunk-4 count

**The door is right and I was wrong.** `## DELTA 3`, section D0.1, publishes

> `hunk 4:  33 lines ( -6 +14)   before-text: 1   after-text: 1`

**SUPERSEDED IN PLACE — the correct figure is `32 lines ( -6 +14)`.** Re-measured
by counting the block as it stands on the page of this very report, rather than by
re-running the script that produced the wrong number:

```
  the published hunk 4, counted off the page:  context=12  minus=6  plus=14  total=32
```

The cause is mine and it is worth naming: my counting script measured
`len(hunk_lines)` where the list came from a `split("\n")` that carries a trailing
empty element, so it reported one more line than the hunk has. **`-6 +14` was
right, the reverse-application was and is exact, and `f7b5b138…334d6` reproduces
from the page either way** — the door reproduced it. Only the line total was
wrong. The other three counts (66, 25, 23) are the door's own and stand.
**A published count that does not reproduce is worth a correction even when it is
cosmetic**, and the correction is appended rather than edited into DELTA 3.

### D4.2 — THE PREMISE UNDER THE PRE-FILTER, PINNED (door finding 1, MINOR). **CURED.**

`_walled` skips a wall outright when `folded not in fold`. That skip is sound only
because `str.casefold` is **compositional over concatenation**, and the door's
point is exact: `grep casefold` over the 155 cases returned **zero lines**, so the
premise was load-bearing and unpinned. It is not a hypothetical failure mode —
`str.lower` **already** has a context rule, for final sigma — and a fold that
acquired one would make the pre-filter skip real matches **in silence, with no
case going red.** That is the one thing a differential sweep and a cost table
cannot catch, because M2 is a pure optimisation and nothing behavioural can kill
it.

**THE POPULATION, derived from the wall constants rather than hardcoded**, so it
follows them if the walls ever move: every code point in U+0000–U+2FFFF whose
casefold is a substring of some wall's casefold (fold width 1–3, since no
character folds longer).

```
  distinct characters                        44
  (character, wall) pairs                   107
  distinct wall SPELLINGS, over EVERY site   83     <- what the case asserts over
       fold width > 1 : 2   ['ß', 'ẞ']
       casefold() != lower() : 3   ['ß', 'ſ', 'ẞ']
         'ß' U+00DF fold 'ss' lower 'ß'  reaches DOSSIER
         'ẞ' U+1E9E fold 'ss' lower 'ß'  reaches DOSSIER
         'ſ' U+017F fold 's'  lower 'ſ'  reaches /sheets/, /exchange/sealed-lane/,
                                                 /crucible/ANSWERS, DOSSIER
```

**I could not reproduce the door's "74 variants across widths 1–3"** — its
counting rule is not published, and none of my three counts is 74. Rather than
adopt a number I cannot derive, the case asserts over **83 spellings, every
substitution site of every character**, and states its own definition in code.

**`İ` and `ı` are in the case, asserted ABSENT, and that is the point of listing
them.** Neither folds into any wall (`İ` → `i̇`, `ı` → `ı`), so neither is in the
pre-filter's alphabet at all: `İ` is a **width** trap for the position walk, which
DELTA 2 cured, not an alphabet one. The coordinator asked for the five to be named
explicitly; three are asserted present and two asserted absent, because that is
what they are.

**The case, in full** (one contiguous 79-line insert, published whole — the rule
DELTA 3 took from the door's round-2 finding 3):

```python

    # WITNESS — THE PREMISE UNDER THE PRE-FILTER, PINNED ON THE INTERPRETER.
    # `_walled` skips a wall outright when `folded not in fold`, and that skip is
    # sound ONLY because `str.casefold` is COMPOSITIONAL over concatenation: fold
    # a path whole and you get exactly what folding its characters and joining
    # them gives. Nothing in this suite said so — `grep casefold` over the cases
    # returned zero lines before this one — and it is precisely the kind of
    # premise that changes underneath a program with no case going red. It is not
    # hypothetical that a fold acquires a context rule: `str.lower` ALREADY has
    # one, for final sigma, and a `str.lower` pre-filter would silently skip real
    # matches here. Pinned over the WHOLE population that can reach a wall,
    # derived from the wall constants themselves so it follows them if they move.
    def test_casefold_is_compositional_over_every_character_that_reaches_a_wall(self):
        walls = session.NEVER_OPEN + session.NEVER_OPEN_SUBSTR
        pieces = set()
        for w in walls:
            wf = w.casefold()
            for k in (1, 2, 3):          # no character in Unicode folds longer
                pieces.update(wf[i:i + k] for i in range(len(wf) - k + 1))
        subs = []                        # (character, wall, that wall spelled with it)
        for cp in range(0x30000):
            c = chr(cp)
            f = c.casefold()
            if f not in pieces:
                continue
            for w in walls:
                wf = w.casefold()
                i = wf.find(f)
                while i >= 0:            # EVERY site, not only the first
                    subs.append((c, w, w[:i] + c + w[i + len(f):]))
                    i = wf.find(f, i + 1)
        # A POPULATION THAT CANNOT BE NON-EMPTY PROVES NOTHING.
        self.assertGreater(len(subs), 100, "the substitute population is empty")
        chars = set(c for c, _, _ in subs)
        for c in ("ß", "ẞ", "ſ"):        # ß  ẞ  ſ
            self.assertIn(c, chars, "%r folds into a wall and must be in scope" % c)
        for c in ("İ", "ı"):                  # İ  ı
            self.assertNotIn(c, chars,
                             "%r folds into NO wall. It is a WIDTH trap for the "
                             "position walk, not an alphabet one for the pre-filter, "
                             "and saying so is the point of listing it here" % c)
        for _, w, spelling in subs:
            self.assertEqual(spelling.casefold(),
                             "".join(x.casefold() for x in spelling),
                             "casefold is NOT compositional over %r: the pre-filter's "
                             "skip is unsound and `_walled` must stop using it" % spelling)
            self.assertIn(w.casefold(), spelling.casefold(),
                          "the pre-filter would SKIP %r, which spells the wall %r"
                          % (spelling, w))
        # THE CONTROL, which is why this rule folds and does not lower. If these
        # ever pass, `str.lower` has changed — re-read the reasoning, do not
        # delete the case.
        self.assertTrue([s for _, w, s in subs if w.lower() not in s.lower()],
                        "str.lower used to miss these spellings")
        self.assertEqual("ΣΣ".lower(), "σς")     # final sigma
        self.assertNotEqual("ΣΣ".lower(),
                            "".join(x.lower() for x in "ΣΣ"))
        # AND ON THE TOOL, not only on the interpreter: a `str.lower` pre-filter
        # lets every one of these back through `guard_path`. Driven for the three
        # characters whose fold and lower actually differ, on every wall each of
        # them reaches and at every site, with the walled file created for real.
        # Volume-conditional both ways, like every case above it: refuse where the
        # two spellings are one file, allow where they are two.
        for c, w, spelling in sorted(set(s for s in subs if s[0].casefold() != s[0].lower())):
            real = self.repo + (w if w.startswith("/") else "/" + w) + "leaf.toml"
            alt = self.repo + (spelling if spelling.startswith("/")
                               else "/" + spelling) + "leaf.toml"
            os.makedirs(os.path.dirname(real), exist_ok=True)
            write(real, self._decoy_state())
            one_file = os.path.exists(alt) and os.path.samefile(alt, real)
            try:
                session.guard_path(alt)
                refused = False
            except RuntimeError:
                refused = True
            self.assertEqual(refused, one_file,
                             "%r names %s file as %r, and the guard %s it"
                             % (alt, "the same" if one_file else "a different",
                                real, "refused" if refused else "allowed"))
```

### D4.3 — THE MUTANT: a `str.lower` pre-filter, and it dies

Built by replacing exactly two lines of the cured file and nothing else —
`fold = probe.casefold()` → `probe.lower()`, and `if folded not in fold` →
`if w.lower() not in fold` — each before-text asserted to occur exactly once.

```
                                              3.14.3            3.12.14
  M7 (the pre-filter lowers) vs the 156   FAILED(4)         FAILED(4)
     killed by:  test_casefold_is_compositional_over_every_character_that_reaches_a_wall   <- NEW
                 test_a_fold_that_widens_on_the_way_in_is_still_the_same_wall
                 test_a_widening_fold_inside_a_longer_component_is_still_the_substring_wall
                 test_a_long_s_spelling_of_a_wall_directory_is_that_wall
  M7 vs the DELTA 3 suite (155)           FAILED(3)         — the three above, without the new one
```

**Identical on both interpreters.** Two honest notes. **The new case is not the
only killer**: three DELTA 3 witnesses already died on M7, because `ß` and `ſ` are
exactly where `lower` and `casefold` part. What the new case adds is that it kills
M7 **over the whole 83-spelling population** rather than on `DOSSIER` and `sheets`
alone, and that it **names the premise** — the three older cases would go red
without telling a reader why the rule folds. And it is a real witness rather than a
tautology: **red against `main`** (26 failures + 6 errors against `main`'s tool,
against DELTA 3's 25 + 6, so exactly the one new case).

### D4.4 — THE RUNS

```
                                                   3.14.3            3.12.14
  this delta (tool + the 156 cases)             156 tests  OK     156 tests  OK
  this delta's tool + MAIN's 116 suite          116 tests  OK     116 tests  OK
  main's tool + THIS witness file               156  FAILED(26, e6)  156  FAILED(26, e6)
  the DELTA 3 package, for the baseline         155 tests  OK     155 tests  OK
```

**155 → 156.** Red sets identical case for case on both interpreters.

**Byte parity — and the honest framing.** `tools/session.py` is byte-identical to
DELTA 3's, so parity against DELTA 3 is **identity by construction, not a
measurement**: no executable byte changed and the suite is not on any CLI path.
What is worth measuring is that the staged tool still stands where DELTA 3 left
it against `main`, so I ran all 96 cells again rather than assert it:

```
  main beside the staged tool, 8 spellings x 12 subcommands, 192 runs, 3.14.3
     64 of 96 byte-identical · 2 identical after the volatile fields · 30 genuinely differ
     exits identical in 82 of 96 · REFUSED: in 0 of 192 runs
     the non-byte-identical cells, by subcommand:
        resume 8 · resume --json 8 · verify --selftest 8 · verify --selftest --json 8
```

**Identical to DELTA 3's table, cell for cell.** The 64 are exactly the eight
subcommands this landing does not change (`status`, `verify`, `doctor`, `docket`,
prose and `--json`) across all eight spellings; the 32 are exactly `resume` and
`verify --selftest`, which are round 1's own two cures and MUST differ.
**0 genuinely differing cells against DELTA 3**, by construction and by the sha
above.

### D4.5 — THE HARD LINK (door finding 2, NIT). **RECORDED, NO CODE CHANGE.**

Reproduced on the staged tool with my own decoy:

```
  inodes: real 40525448 · hard link 40525448 · same file: True
  --state <x>/sheets/DECOY.toml       exit 2  REFUSED 1  canary 0
  --state <x>/plain_hardlink.toml     exit 0  REFUSED 0  canary 2   <- STILL DISCLOSES
```

Correctly out of scope: closing it means `stat`-ing every file under every wall on
every guard call. The door's point is about the **wording**, and it is fair — the
DELTA 3 closing sentences lead with the two write cures, and a reader could come
away thinking the read side is now shut. **It is not. For the banner, in one
sentence: a HARD LINK into a wall is still read and echoed at exit 0, because it
is the same inode under a name carrying no wall word — so the read side is closed
against spellings and symlinks, not against hard links.** Already in DELTA 3's
non-coverage list; restated here in the words a reader needs.

### D4.6 — ACCOUNTING

Package hygiene: **4 regular files, 0 symlinks, 0 `__pycache__`, 0 `*.pyc`, 0
dotfiles.** Nothing was imported from the package in place; the suite was written
in only at the end, by the same script that produced the copy every run above
used (`cmp`: IDENTICAL). The 79-line insert contains **0** at-signs, and so does
this section, so `spine.pii.addresses_a_person` reads `False` on both.

**The founder's checkout, and a state a reader must not reconcile against the
door's.** The door's timestamped erratum records it at 01:05 IST carrying the
applied package — 6 modified paths hashing to the four doored digests. **I
measured it at 01:25 IST and it is CLEAN**: `git status --porcelain` → **0
lines**, `rev-parse HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` (unmoved),
and all four working-tree files hash to `main`'s, not to the package's
(`tools/session.py` → `f9e25724…`). **The application has been reverted since the
door measured it.** None of this is mine: I wrote nothing into the checkout at any
point, ran only `status`, `rev-parse` and `show` there, and every run of mine
passed an explicit `--repo` into my own scratch. I record it for the same reason
the door recorded its own correction — so nobody reconciles "applied, 6 lines"
against a tree that now says clean.

Never opened at any point: `sheets/*`, `exchange/founder-lane/*`,
`exchange/sealed-lane/*`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`, or
`~/Work/Libration Docs` — every walled path was deleted from my scratch clone
before anything ran, and every wall test used a decoy I created holding nothing
but `DECOY-CANARY-853-NOT-REAL-CONTENT`. No secret, token or person-datum is
printed above. No model call, no GitHub post. `SPINE_TEST_WORKER=853`, mine alone;
no container started, none removed. **No dry run of any window was executed
anywhere, and none against the founder's checkout.** My scratch directory is
removed.

*Two numbers in this section correct earlier ones of mine: the hunk-4 line total,
and the population count I could not reconcile with the door's 74 and therefore
did not adopt. Both corrections run against my own earlier page, and both are
appended rather than edited in.*
