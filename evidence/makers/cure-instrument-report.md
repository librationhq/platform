# CURE REPORT — `tools/session.py` and its door

**Maker:** the cure agent. **Date:** 2026-09-05.
**Files owned and changed:**

| file | lines | sha256 |
|---|---|---|
| `build/arch/tools/session.py` | 2844 | `c32db63ecb847a837b2982c960419d8c55ea6daa8c780dc430780b5f90fb320f` |
| `build/arch/packages/spine/tests/test_session_tool.py` | 1677 | `8e247a69a002a6c531ca10262a6e5d104fcd2e46a2d6756510e568f7f32db178` |
| `build/arch/session/STATE.toml` (`[campaign]` block only) | — | `418be9a81139639f9a2a4aa7f634d73dfa28c6e72a04a010df8386d6824d9ef7` |

**Suite:** 51 cases (1 permanently skipping) → **114 cases, 0 skipping**, green on
Python 3.14.3 and 3.12.14. No database, no network, no `gh`.

**Mutation evidence:** 24 mutations applied to the cured build and the whole
suite run against each. **24 of 24 killed, no survivors.** Every mutation run
was done against an isolated copy under the scratch directory, not the shared
working file — see *My own errors*, item 6, for why that matters.

Twelve defects were routed. **All twelve are cured.** Two further defects were
found by mutating the cure itself and one by a door — all three are cured; the
door's is that my cure for finding 11 reached the prose path and stopped there
(section 11b). Two refinements arrived
from the coordinator mid-work and both are taken. One extra cure (`devin`) was
routed from the adapters maker and is taken, with its unverifiable half marked
rather than guessed.

---

## 1. `pause` never cleared `[in_flight]`, and its status literal was a constant

**What was wrong.** `set_in_flight(...)` was called only under `if args.in_flight`,
so a *clean* pause left the previous declaration standing — the next hand read a
landing that had finished days before. And the literal written was the constant
`"landing"` whatever the hand described.

**What I changed.**

* A pause now **always** writes the `[in_flight]` row. A clean pause writes
  `status = "none"`, `description = ""`, `pr = 0`, `branch = ""`.
* The status literal is either **DERIVED** or **NAMED**, never guessed. A new
  `--kind {landing,arc,door}` names it. It is derived without the flag in exactly
  one case: **an open pull request**, because a pull request *is* a landing in
  flight. Nothing else derives it.
* If `--in-flight` is given, no pull request is open, and no `--kind` is passed,
  `pause` **refuses** (exit 1) and names the flag.
* If the state file will not parse, `pause` writes nothing into it and says so
  loudly: *"this program will not write into a file it could not read."*

**What I rejected.** Deriving `landing` from `branch != "main"`. That is defect 2
committed a second time: a branch carries an arc and a door as readily as a
landing, and a check keyed on a state that cannot distinguish the cases decides
by accident. Refusing is loud; a wrong literal in a state file is silent.

**Two-sided proof.**

```
MUTATION M8-pause-never-clears
  ok, state_msg = set_in_flight(w.state["path"], "none", "", 0, "")
      ->  ok, state_msg = (True, "skipped")
  Ran 114 tests  FAILED (failures=2)
      test_a_clean_pause_clears_a_stale_declaration
      test_the_escape_hatch_records_an_assertion_and_declares_nothing
  AssertionError: 'landing' != 'none'

MUTATION M17-pause-kind-always-landing
  kind = "landing"   # only when a PR is open
      ->  kind = "landing"   # always
  Ran 114 tests  FAILED (failures=1)
      test_pause_refuses_to_guess_the_kind_and_changes_nothing
```

Green side: `test_the_kind_is_the_hands_word_not_the_constant_landing` writes
`--kind door` and reads `status = "door"` back out of the file;
`test_an_open_pull_request_derives_the_kind_because_that_is_a_landing` reads
`status = "landing"`, `pr = 42`.

**Adjacent defect found while curing this, not in the routed twelve.** `pause`
counted its OWN uncommitted log as a dirty tree, so **pausing twice in a row was
impossible**. The declared paths (`session/HANDOFF_LOG.md` and the state file)
are now excluded from the refusal. The suite's existing
`test_pause_is_append_only` had been passing over this for its whole life because
it ignored both exit codes: the second pause was refused, nothing was appended,
and `second.startswith(first)` was trivially true. That case now asserts both
codes and the entry count.

---

## 2. A stale declaration read as `AGREE`, and confirmed itself with its own dirt

**What was wrong.** Any non-empty `signals` list plus `declared != "none"` gave
`AGREE`. Being on a non-`main` branch was a signal. And `session/STATE.toml` —
the file the declaration lives in, which `pause` writes and does not commit —
counted as a dirty path corroborating the declaration. **Editing the declaration
created the dirt that confirmed it.**

**What I changed.** `in_flight()` was rewritten around two separations, both
carried in its docstring:

* **A declaration may not corroborate itself.** `declared_dirty_paths(w)` returns
  the handoff log and the state file (resolved repo-relative, so a `--state`
  override outside the repo is handled). Both are reported as `DECLARED` and
  **never** as evidence.
* **Being on a branch is not a landing in flight.** Every measured fact is now
  either `corroborating` (an open pull request, a real dirty path, a line removed
  from the append-only log) or `ambient` (the branch). Ambient facts print and can
  never turn a declaration into `AGREE`.

The asymmetry is deliberate and runs to the restrictive side: against a
declaration of `"none"`, an ambient fact is still something the declaration does
not explain, and it disagrees. Against a declaration of work in flight, it
corroborates nothing.

A stale declaration now reads `DISAGREE` with the note beginning
`STALE DECLARATION.` and, when a branch was the only thing measured, *"The one
thing measured — HEAD is not on main: … — is ambient and corroborates nothing."*

A new `verify` row also checks that `in_flight.status` is one of
`['none', 'landing', 'arc', 'door']`; a status the program cannot read is a
declaration it cannot reconcile.

**Two-sided proof.**

```
MUTATION M7-in-flight-always-agrees   (delete the stale-declaration branch)
  Ran 114 tests  FAILED (failures=5)
      test_a_branch_alone_never_corroborates_a_declaration
      test_disagree_when_declared_landing_but_the_world_is_clean
      test_every_falsification_turns_its_own_row_red
      test_the_state_file_is_never_evidence_for_the_claim_it_carries
      test_the_verifiers_exact_false_claim_no_longer_reads_agree
  AssertionError: 'AGREE' != 'DISAGREE'

MUTATION M14-state-file-corroborates-itself   (drop it from declared paths)
  Ran 114 tests  FAILED (failures=3)
      test_pause_is_append_only
      test_the_state_file_is_never_evidence_for_the_claim_it_carries
      test_the_verifiers_exact_false_claim_no_longer_reads_agree
```

Green side: `test_an_open_pull_request_does_corroborate` and
`test_a_real_dirty_path_does_corroborate` both still read `AGREE`, so the check
was not weakened into uselessness. `test_an_uncorroborated_declaration_with_gh_unknown_is_incomplete`
proves an unmeasurable pull-request count still yields `INCOMPLETE`, not a stale
verdict.

**The verifier's own falsification now runs on every `--selftest`.** It is
falsification #9 in `FALSIFICATIONS`: *"in_flight declares work in flight over a
CLEAN, COMMITTED tree with no pull request — the stale declaration an independent
verifier hand-wrote and got AGREE for."*

---

## 3. The in-flight renderer asserted three facts it did not measure

**What was wrong.** `out.append("    measured  %s" % ("; ".join(signals) if signals
else "clean tree, no open PR, on main"))`. With `git` off the `PATH`, this printed
three unmeasured facts directly under *"every line below was measured just now,
not remembered."* The JSON was honest throughout; only the human renderer lied,
and it lied in the reassuring direction.

**What I changed — twice.** My first cure guarded the fallback the way the
sibling site at the old line 991 is guarded. The coordinator was right that this
was the weaker of two cures, and I took the stronger one:

> *"a row labelled `measured` that can ever carry a default is mislabelled,
> because the label is the claim."*

**The default no longer exists in the file.** `in_flight()` now returns
`observations` — facts that were measured and are not signals: *the tree was read
and was clean*, *`gh` was asked and said none*, *the branch was read and is main*.
Each names the command that produced it. The row prints `signals + observations`,
one per line, and when both are empty it prints the loud nothing.

Measured just now, with a `PATH` carrying no `git` and no `gh`:

```
  IN FLIGHT: INCOMPLETE
    declared  status='door'
              a door is out on route/apply.py and a verdict is owed
    measured  NOTHING — the measurement did not come back. See UNKNOWN below.
              This is not a clean answer; it is no answer, and it must never
              be read as one.
    UNKNOWN   the working tree could not be read (git: not installed)
    UNKNOWN   `gh` is not installed — the open-pull-request count is UNKNOWN, not zero
    UNKNOWN   the branch could not be read
```

And on a repository it *could* read:

```
    measured  the tree is clean (git status --porcelain --untracked-files=all)
              no pull request is open — this clone has no git remote …
              HEAD is on main (git branch --show-current)
```

**Two-sided proof.**

```
MUTATION M2-always-reassuring   (print the old default unconditionally)
  Ran 114 tests  FAILED (failures=4)
      test_every_measured_line_is_an_observation_naming_its_command
      test_it_claims_nothing_when_nothing_could_be_measured
      test_it_prints_the_signal_instead_when_one_contradicts_it
      test_the_default_string_does_not_exist_in_the_tool_at_all

MUTATION M23-observations-dropped
  Ran 114 tests  FAILED (failures=1)
      test_every_measured_line_is_an_observation_naming_its_command
```

`test_the_default_string_does_not_exist_in_the_tool_at_all` reads the tool's own
source and fails if the string `clean tree, no open PR, on main` appears on any
non-comment line. A default a guard protects is one edit from being printed
again; a default that is not in the file cannot be.

**The second thing from the coordinator's run, taken.** `DRIFT  CARD_SHA256 =
NOT FOUND` in a tree with no `3_Engineering.md` collapsed two states into one
word. `DRIFT` says a pinned value moved; *the file the pin lives in is not here*
is a different diagnosis, and on a fresh clone missing its constitution it is the
whole diagnosis. There is now `pin_verdict()` returning `OK` / `DRIFT` / `ABSENT`,
and a `why` distinguishing *the file is not in this tree at all* from *the file
is here but carries no `CARD_SHA256 = "..."` line*:

```
    ABSENT  CARD_SHA256 = 3_Engineering.md is not in this tree at all
            want e6859954…   (the CARD_SHA256 = "..." assignment in 3_Engineering.md)
```

`verify`'s PIN row carries the same distinction. Killed by
`M22-absent-pin-reads-DRIFT` → `test_an_absent_constitution_reads_ABSENT_and_not_DRIFT`.

---

## 4. `status` exited 0 with a destroyed state file

**What was wrong.** `cmd_status` returned `0` unconditionally (and
`0 if w.repo_exists else 2` in JSON mode), while the program's own docstring gives
exit 2 to *"the state file will not parse."*

**What I changed.** `World.state` gained an `unparseable` key, so *absent* and
*destroyed* stopped being one fact, and a new `status_rc(w)` applies the contract:

* **2** — the repository is missing, **or the state file will not parse**;
* **1** — the state file is absent, which leaves the docket, the authority line
  and the declared in-flight state unanswerable;
* **0** — otherwise.

`resume` inherits it. The degraded banner now names the code it will return:
`STATE FILE — BROKEN INSTRUMENT (this command exits 2)`. The module docstring's
exit-code block was rewritten to enumerate every case, including every `pause`
refusal.

**Two-sided proof.**

```
MUTATION M11-status_rc-always-zero
  Ran 114 tests  FAILED (failures=3)
      test_resume_carries_the_same_code
      test_status_really_exits_two_over_a_destroyed_state_file
      test_the_contract_in_this_files_own_docstring
  AssertionError: 1 != 2
```

`test_the_contract_in_this_files_own_docstring` asserts 0, then 2, then 1 on the
same repository as the state file is destroyed and then removed.

---

## 5. `verify` asserted that `campaign.repo` — one machine's path — exists

**What was wrong.** `campaign.repo` was pushed into the generic path-exists loop.
On a fresh clone on another laptop — *the whole point of this architecture* — the
first command a resuming mind runs went red for a reason that had nothing to do
with the repository's health.

**What I changed.** The row now asks the right question — *does it NAME the
repository being verified* — with three outcomes:

* it resolves to the same real path → **PASS**;
* it names a **different directory that exists on this machine** → **FAIL**, with
  *"Two clones, and the state file points at the other one — every fact below was
  read from the second"*;
* it names a path not on this machine → **WARN**, not a check. *"That is EXPECTED
  anywhere but the machine the state file was written on: it is a machine-local
  pointer, not an invariant of the tree."*

**What I checked and did not need to change.** Every other path in the real
`STATE.toml` — all of `[pointers]`, every docket `path`/`brief`/`door`, and
`resources.worker_id_ledger` — is repository-relative, so `campaign.repo` was the
only member of this class. I verified that by reading the file rather than
assuming it.

I also added the semantics to the `[campaign]` block of `STATE.toml`, which is the
one block I own, so the next hand reading a WARN knows why it is a WARN.

**Two-sided proof:** `test_a_path_from_another_machine_is_a_note_not_a_red_row`
(no red row, a warning naming it), `test_naming_this_repository_passes` (exactly
one row, green), `test_naming_a_different_clone_that_exists_is_red` (exactly one
row, red, containing *"NOT the repository being verified"*).

---

## 6. `resolve_repo` fell back to a hardcoded path, and `--help` had the order wrong

**What was wrong.** Run from a non-git directory, `resolve_repo` returned
`DEFAULT_REPO` and the program silently measured the maker's real repository and
reached real GitHub about it. Separately, `--help` stated the precedence as
this-file's-parent then `$LIBRATION_SESSION_REPO`; the code checked the
environment first.

**What I changed.**

* **`DEFAULT_REPO` and `DEFAULT_WORK` are deleted.** There is no absolute machine
  path anywhere in `session.py`. `resolve_repo` returns `(repo, how)` and `repo`
  is `None` when nothing resolves — a **refusal**, exit 2, printing the four
  things it tried and *"There is deliberately NO fifth step."*
* The working directory's last resort is now `<repo>/evidence` — inside the tree
  being measured — instead of a path on one laptop.
* **Which of the two was wrong: `--help`.** The code's order is right. An
  environment variable is an instruction a hand gave; this file's location is a
  guess about where it was copied; an instruction outranks a guess. `--help` now
  states the code's order, and `test_the_help_states_the_order_the_code_uses`
  asserts the two names appear in that order in the generated help text.
* The maker's-clone constant moved into the **test file**, where it is only a
  place to look and where its two cases skip on every other machine.

**Two-sided proof.**

```
MUTATION M10-resolve_repo-falls-back   (restore the hardcoded return)
  Ran 114 tests  FAILED (failures=3)
      test_it_refuses_rather_than_falling_back_to_a_hardcoded_path
      test_main_exits_two_when_nothing_resolves
      test_no_absolute_machine_path_survives_in_the_tool
  AssertionError: '/Users/deepankerseth/Work/Libration AI Platform' is not None :
      a repository was resolved that nobody named
```

Green side: `test_the_environment_variable_outranks_this_files_parent` builds a
directory that IS a clone, points `session.__file__` inside it, sets the variable,
and requires the variable to win. `test_this_files_parent_is_used_when_no_variable_is_set`
requires the parent to win when it does not.

---

## 7. Four mutations killed nothing

All four are now killed, and each was **driven** against the specific mutation it
targets. Full battery below; here are the four the verifier named.

```
MUTATION M1-remembered-commit
  out.append("  commit   %s  (%s)" % (w.head["short"], w.head["full"]))
      ->  out.append("  commit   %s  (%s)" % ("deadbee", "deadbeef…"))
  Ran 114 tests  FAILED (failures=1)
      test_status_prints_the_commit_it_just_measured
  AssertionError: '1345bd47773480ea3f3a6424f46031582b9e15f4' not found in
      '  commit   deadbee  (deadbeefdeadbeefdeadbeefdeadbeefdeadbeef)' :
      the commit line is not the commit git reports

MUTATION M2-always-reassuring        → 4 cases (see defect 3)

MUTATION M3-every-PIN-is-OK
  rows.append((p["ok"], "PIN",  ->  rows.append((True, "PIN",
  Ran 114 tests  FAILED (failures=5)
      test_a_wrong_card_pin_turns_its_row_red
      test_a_wrong_vision_pin_turns_its_row_red
      test_an_absent_constitution_reads_ABSENT_and_not_DRIFT
      test_every_falsification_turns_its_own_row_red
      test_no_pin_row_reads_pass_with_got_and_want_different
  AssertionError: True is not false : [(True, 'PIN', 'CARD_SHA256 = ffffffff…
      (want e6859954…) — the CARD_SHA256 = "..." assignment in 3_Engineering.md')]

MUTATION M4-every-SEALED-is-OK
  rows.append((os.path.exists(…), "SEALED",  ->  rows.append((True, "SEALED",
  Ran 114 tests  FAILED (failures=2)
      test_a_missing_sealed_path_turns_its_row_red
      test_every_falsification_turns_its_own_row_red
  AssertionError: 0 != 1 : [(True, 'SEALED', ".github/workflows/ai-code-gates.yml
      exists (read-only, founder's hand only)"), …]
```

`test_no_pin_row_reads_pass_with_got_and_want_different` targets the *shape* of
the M3 defect rather than one instance of it: for every PIN row it parses the
`got` and `want` printed **in that row's own detail** and requires the row's
verdict to agree with them. That is the direct door on `PASS` printed beside two
visibly different values.

**The green sides are all present**, because a test that only reds is half a
test: `test_every_sealed_row_is_green_when_all_twelve_are_there`,
`test_the_card_pin_is_green_on_the_covenant_value`, and — since the covenant's
vision digest cannot be forged — `test_the_vision_pin_is_green_on_a_matching_digest`,
which moves the WANT to the digest of a file the case writes, leaving the
predicate under test unchanged.

### 7b. A fifth defect, found by mutating the cure

`bad = 0` in `cmd_verify` — *verify always passes* — **passed my whole cured
suite.** Nothing asserted that `verify` exits 1 on drift, exits 0 on a healthy
tree, or that its printed *"N of M checks hold"* agrees with the rows above it.
`TestVerifyVerdictAndTally` now does all three, including a from-scratch
healthy-tree fixture (every sealed path, the covenant card value, a mirrored
pair, no phantom, no fill marker, and a declaration the dirty tree corroborates).

```
MUTATION M5-verify-always-passes
  Ran 114 tests  FAILED (failures=1)
      test_drift_exits_one_and_the_tally_is_the_rows
  AssertionError: 0 != 1
```

### 7c. A sixth, same way

`git status --porcelain` **collapses a wholly-new directory into a single
`?? session/` row**. A program whose only job is honest measurement reported
`1 path` for four hundred new files — and the one path a pause is allowed to
leave went unrecognised, because the row said `session/` and not
`session/HANDOFF_LOG.md`. That is the mechanism behind the double-pause failure
in defect 1. `porcelain` now passes `--untracked-files=all`.

```
MUTATION M19-porcelain-collapses-untracked
  Ran 114 tests  FAILED (failures=1)
      test_untracked_files_are_counted_one_by_one_not_collapsed
  AssertionError: Lists differ: ['brandnew/'] != ['brandnew/a.md', 'brandnew/b.md']
```

---

## 8. `--selftest` was a tautology with respect to every predicate

**What was wrong.** It took the first already-passing row, overwrote its recorded
boolean, and asserted the boolean was `False`. No predicate was ever re-evaluated.
It said of itself that it *"falsifies a row it has just watched pass and requires
that row to turn red"* — true of one row of sixty-three, and read as assurance
about all of them.

**What I changed.** I took the first option offered — make it re-evaluate against
a genuinely falsified world — and I took the stronger form of it.

The first design I considered would have re-run *copies* of each predicate
(`os.path.exists`, a digest comparison, the marker regex) against temporary
inputs. **I rejected it**, because it would have survived all four of the
verifier's mutations: those mutate the row construction in `cmd_verify`, and a
self-test carrying its own second copy of the predicate proves only that the copy
agrees with itself.

Instead:

* `cmd_verify` was split. **`verify_rows(w)` produces every row**; `cmd_verify`
  prints them. Nothing else changed about them.
* `selftest_predicates()` **builds a whole repository under `tempfile.mkdtemp()`
  designed to fail every family** — no sealed paths, both phantoms present, a
  falsified `CARD_SHA256`, a `1_Vision.md` that is not the vision, `schema = 999`,
  a `campaign.repo` pointing at a different directory that exists, a pointer at a
  path that is not there, `in_flight.status = "wing"` (not in the vocabulary *and*
  uncorroborated), a `CLAUDE.md`/`AGENTS.md` pair differing by one word outside
  the harness block, an unfilled `__SHA__`, and a recorded kill given a `RESULT:`
  line. It `git init`s, adds and commits, so the tree is **clean** — an
  uncommitted fixture would leave everything untracked and a dirty tree would
  accidentally corroborate the declaration.
* It then runs **`verify_rows` on it** — the same function — and requires each of
  the twelve falsifications to turn its own row red, matched by kind **and** by a
  needle in the row's detail.
* The output prints all twelve, and then prints **what it does not cover**, from
  `SELFTEST_UNCOVERED`, so the check never again describes itself as stronger
  than it is. What it names as uncovered: the both-readers-agree row (falsifying
  it needs a file the two TOML readers read differently, which is a research
  problem, not a fixture); the FILL missing-file branch; and **everything outside
  `verify`** — `status`, `docket`, `doctor`, `pause` and `resume` produce no rows,
  *"so `--selftest` says nothing whatever about them, including about the RESUMED
  block's own claim that every line in it was measured."*
* The old pipeline falsification is **kept**, as half (B), and now says exactly
  what it proves: *"This proves a red PROPAGATES. It proves nothing about any
  predicate."*

**The proof that this is not the old tautology.** Driven against the two
mutations that used to pass it with `SELFTEST OK` and exit 0:

```
### CURED (no mutation)
SELFTEST OK — all 12 falsifications listed above turned their own row red …
    exit=0

### MUTATION M3 — every PIN row reports OK
        *NOT RED* PIN CARD_SHA256
        *NOT RED* PIN 1_Vision.md sha256
SELFTEST BROKEN — 2 falsifications did NOT turn a row red in a repository …
    exit=2

### MUTATION M4 — every SEALED row reports OK
        *NOT RED* SEALED .github/workflows/ai-code-gates.yml
SELFTEST BROKEN — 1 falsification did NOT turn a row red in a repository built …
    exit=2
```

The documentation in `cmd_verify`'s docstring, in `--selftest`'s help text, and in
the printed output was rewritten to match. All three now say the same thing.

---

## 9. One test was dead on every machine

**What was wrong.** `test_the_folded_in_mirror_check_is_the_siblings_verbatim`
searched `packages/spine/tests/harness/mirror_check.py` and
`session/harness/mirror_check.py`. The file ships at `tools/mirror_check.py`,
beside `session.py`, and has never been at either. It skipped always, everywhere,
and a skip reads as a pass in a green run.

**What I changed.** It looks where the file actually is —
`os.path.dirname(session.__file__)/mirror_check.py`, which is correct both before
and after the landing — and **a missing sibling is now a FAILURE, not a skip**.
The two files ship together; if the source is absent, the verbatim claim cannot be
checked, and an unfalsifiable claim in this program is the defect it exists to
cure.

**Proof it is no longer dead:** the suite reports **`skipped=0`** where it
reported `skipped=1`, and the case is one of the three killed by
`M6-mirror-ignores-differences`. The folded-in block does match its source byte
for byte — 96 lines, verified.

---

## 10. `resume` never read or named `session/HANDOFF_LOG.md`

This was ranked the single most important thing for the founder's stated purpose,
and it was.

**What I changed.**

* `parse_log(text)` reads the log's own documented format,
  `## <ISO-8601> · <harness> · <pause|resume>`. An entry with no type field is
  reported as **unknown** and **never guessed to be a pause**.
* `resume_log_view(w)` finds the newest entry **marked `pause`** and prints it,
  then names what has been recorded since.
* `cmd_resume` prints it **before** the harness adapter, under a heading that says
  what it is: *"WHERE THE PEN WENT DOWN — the newest `pause` entry in
  session/HANDOFF_LOG.md, verbatim. This is the one thing in this program nobody
  can re-derive from the tree."* It is also in `resume --json`.
* When there is no log, or no entry, or no entry marked `pause`, it says so
  **loudly**: *"NO PAUSE HAS EVER BEEN RECORDED IN THIS TREE. … That is not the
  same as a clean handoff — it is the absence of one."*
* `pause`'s closing paste now says the next command reads the log rather than
  walking past it.

**How much of the entry, and why.** **The whole entry, verbatim**, capped at 60
lines (`LOG_ENTRY_MAX_LINES`). A `pause` entry is bounded by construction — about
a dozen lines plus at most forty porcelain rows — so 60 prints one whole and only
a hand-written monster is cut. I chose whole over a summary because a truncated
handoff note is the exact failure this instrument exists to end: **the part that
gets cut is the part nobody re-derives.** When it does cut, it says how many lines
it did not print and gives the `sed` command to read the rest.

**Why the newest *pause* and not the newest *entry*.** Because of defect 11:
`resume` now writes entries of its own, so the newest entry is very often a
resume, and the note saying where the pen went down would be buried under the
record of people picking it up. `resume` shows the newest pause and, beneath it,
*"2 entries recorded AFTER it:"* with their headers.

**Two-sided proof.**

```
MUTATION M9-resume-ignores-the-log
  Ran 114 tests  FAILED (failures=1)
      test_resume_prints_the_newest_pause_entry_verbatim
  AssertionError: 'the walk join is half-rewritten' not found in 'RESUMED — …'

MUTATION M12-parse_log-returns-nothing
  Ran 114 tests  FAILED (failures=5, errors=1)
      test_an_entry_with_no_type_field_is_not_guessed_to_be_a_pause
      test_resume_json_carries_the_newest_pause
      test_resume_json_writes_the_entry_and_says_that_it_did
      test_resume_prints_the_newest_pause_entry_verbatim
      test_resume_writes_its_own_entry_with_the_type_the_format_mandates
      test_the_newest_pause_is_shown_even_under_later_resumes
```

---

## 11. `resume` wrote no log entry, and machine entries omitted the type field

**What I changed.** `handoff_entry(w, harness, kind, tail)` builds every entry in
the format the log's header mandates, **including the `· pause` / `· resume`
field**, and `append_log` writes it. `pause` writes `· pause`; `resume` writes
`· resume` with the commit, the tree, the pull-request line, the harness and how
it was detected, the next docket item, and **the header of the pause it resumes**
(or `NONE RECORDED IN THIS TREE`). The header written for a brand-new log now
states the format too.

**What I decided.** `resume` appends **every time**, with no dedupe. I considered
suppressing an entry when the newest one is already a resume at the same commit
from the same harness, and rejected it: *"the same commit and the same harness"*
is a guess that the same hand is running, and it would silently swallow a genuine
second hand. Five resumes in a row **is** what happened, and the display keys on
the newest *pause*, so the noise buries nothing.

**Two-sided proof.**

```
MUTATION M20-resume-writes-no-entry
  Ran 114 tests  FAILED (failures=3)
      test_resume_json_names_the_failure_when_it_cannot_write
      test_resume_json_writes_the_entry_and_says_that_it_did
      test_resume_writes_its_own_entry_with_the_type_the_format_mandates
```

That last case pauses in `aider`, resumes in `codex`, and asserts the parsed log
reads `['pause', 'resume']` and `['aider', 'codex']`.

### 11b. The cure reached the prose path and stopped there

**Found by a door, and I drove it myself before touching it — one relay is one
too many for a claim about my own file.** `cmd_resume` returned above the append
whenever `--json` was set. Measured on a throwaway clone, before the fix:

```
md5 after pause : ec3c514a89f77cffb8cd060c80492b20   entries: 1
$ session.py resume --repo ... --harness codex --json     exit=0
md5 after resume: ec3c514a89f77cffb8cd060c80492b20   entries: 1
JSON top-level keys : ['adapter', 'handoff_log', 'harness', 'hold']
$ session.py resume --repo ... --harness codex            (human path)
entries after human resume: 2
```

The log was untouched, the exit code was 0, and **no field said so** — so every
harness that WRAPS this tool rather than reading its prose recorded nothing and
could not tell. Finding 11 was that `resume` wrote no entry at all; my cure
reached the human path and stopped there.

**And it was worse than plain silence.** The payload already carried
`handoff_log` — the READ view, what the last pause said — which a caller could
easily take for an answer to a question it does not answer.

**What I changed.** The write moved **above both returns, to one call site**, and
the payload gained a separate `handoff_log_entry` object carrying `written`,
`path`, `header` and `error`. One call site deliberately: this defect exists
because the write was reachable from one branch of two, and a second write site is
the shape that produced it. The visible cost is that the RESUMED block now
measures a tree this run has already added a line to — the log is a DECLARED path,
so it prints as declared and not as drift. The human reading order is unchanged:
only the write moved up, the confirmation line stays where a reader expects it.

Driven after the change, both sides:

```
md5 after pause : 7ee55526205e0661f739b84eba8b72f0   entries: 1
$ session.py resume ... --json                            exit=0
md5 after resume: b875c635eff1bc97b99d1c6a4c6169d2   entries: 2
keys: ['adapter', 'handoff_log', 'handoff_log_entry', 'harness', 'hold']
handoff_log_entry: {"written": true, ..., "header": "## ... codex . resume", "error": null}

# and with the log path made unwritable
handoff_log_entry: {"written": false, ..., "error": "could not append to ..."}   exit=0
```

**Still exit 0, and a door drove that and agreed.** A clone that cannot be written
to is not a fact about the repository's health, and reddening on it would be
defect 5 in a new costume. `written: false` **with a reason** is what a caller
acts on; silence is what it cannot.

```
MUTATION M24a-json-path-skips-the-write     FAILED — 2 cases
MUTATION M24b-json-payload-drops-the-field  FAILED — 2 cases
```

---

## 12. With `gh` unreachable a clean pause was impossible

**What was wrong.** An `UNKNOWN` pull-request count refused the pause, and the
only way through was `--in-flight`, which stamped `status = "landing"` and
**manufactured a false in-flight state to record a pause that was in fact clean.**
The refusal was right; the escape was a lie.

**What I changed.** A new `--no-open-pr`: *"you have checked BY HAND that no pull
request is open."* With it:

* the pause proceeds and `[in_flight]` is cleared to `"none"`;
* the log records it as an **assertion, not a measurement**:
  `- open pull requests: NONE — **ASSERTED BY THE HAND** (`--no-open-pr`), NOT
  MEASURED. The tool could not measure it: <why>`;
* **the measurement outranks the assertion.** If `gh` did answer and a pull
  request *is* open, `--no-open-pr` is **refused**: *"`gh pr list` MEASURED #9.
  The measurement wins. Drop the flag."*

The refusal text now names `--no-open-pr` as the way through and says explicitly:
*"Do not reach for `--in-flight` to get past this: it would declare a landing that
is not happening."*

**Two-sided proof.** Cases reach the `gh`-unknown branch by adding a remote (so
`git remote` cannot settle it) and hiding `gh` from `shutil.which` — **no network
is touched**.

```
MUTATION M21-assertion-recorded-as-measurement   (log it as a plain "0")
  Ran 114 tests  FAILED (failures=1)
      test_the_escape_hatch_records_an_assertion_and_declares_nothing
```

Plus `test_the_refusal_stands_and_names_the_honest_escape` and
`test_a_measurement_that_contradicts_the_assertion_refuses`, which also asserts
that nothing was written to the state file.

---

## ROUTED IN LATE — Devin Desktop

**What I did.** `--harness devin` resolves to `session/harness/devin.md`, which is
the adapters maker's pointer at `windsurf.md`. That path works and is now doored
by `test_harness_devin_resolves_to_the_pointer_and_not_to_generic`.

**What I did NOT do, and why.** **I did not invent an environment variable.**
Devin is not installed on this machine and no first-party source names what a
Devin Desktop build sets. **Environment detection for Devin is UNVERIFIED and is
not implemented.** A detection rule guessed from that would send an operator to an
adapter and tell them it had *measured* which tool they were in — which is the
same species of defect as everything else in this report.

**What I built instead.** The gap is **measured and printed**, not hidden:

* `HARNESS_ENV` was lifted to module scope, so the detection table is a value the
  program can reason about.
* `World.undetectable` is **derived at run time** as a set difference between the
  adapters on disk and the names any rule can produce. It is not a written-down
  list, so a new adapter with no detection rule appears there on the day it is
  added.
* `UNDETECTABLE_WHY` records the evidence — or, for Devin, the **named absence**
  of it.
* `doctor` prints the block, with the count carrying its derivation and every
  member enumerated beneath it:

```
  CANNOT BE DETECTED — 2 of the 9 adapters on disk have no rule in this
  program's environment table, so a session in one is reported as 'claude-code'
  and the operator never reaches the file written for them. Pass --harness <name>.
    copilot
        no reason is recorded here: nobody has looked into what this tool
        sets, and nothing was guessed.
    devin
        Devin Desktop is the current name of the editor released as Windsurf,
        and its adapter is session/harness/windsurf.md … NO FIRST-PARTY
        EVIDENCE of what environment variable a Devin Desktop build sets was
        available when this was written … so THERE IS NO DETECTION RULE AND
        NONE WAS INVENTED. Pass --harness windsurf for the adapter, or
        --harness devin for the pointer at it. If you are in Devin and can
        read your own environment, `env | sort` and add the variable to
        HARNESS_ENV — one line, with the evidence in the commit message.
```

* The `generic` / `bare-terminal` fallback message names them too, so an operator
  who never runs `doctor` still sees it: *"THIS PROGRAM CANNOT DETECT copilot or
  devin FROM THE ENVIRONMENT — pass `--harness <name>`."*

**The third option I rejected: following the pointer transparently.** It would
require `session.py` to parse prose in a file it does not own. If the adapters
maker rewords that first line, pointer-following stops working **silently** —
which is the opposite of failing loudly. And it is not needed: the pointer's first
line already says *"read `session/harness/windsurf.md`"*, so the cost of not
following it is one file open. Ladder rung one: it does not need to exist.

**`copilot` has the same gap** and no recorded reason. That surfaced only because
the list is derived. Somebody should look into it; I did not, because I have no
more evidence about Copilot than about Devin.

`test_no_devin_environment_variable_was_invented` locks the decision: it asserts
no `DEVIN*` key is in `HARNESS_ENV`, and that with `DEVIN_SESSION_ID` set in the
environment the tool reports `generic` and says it cannot detect devin. A later
hand who adds a rule must change that case, and read why it exists.

---

## WHAT I COULD NOT FIX, AND WHAT IT WOULD TAKE

**1. The suite is 4.9 seconds, not "about a second and a half."**
Measured, both interpreters, in the same minute:

```
python3.14  Ran 114 tests in 4.609s   OK
python3.12  Ran 114 tests in 4.783s   OK
git subprocess spawns by the whole suite = 263
cost of one `git status --porcelain` on this machine, measured in the same minute = 14.0 ms
```

263 × 14.0 ms = 3.7 s of the 4.6. The wall clock is **not a stable number on this
machine** — I measured the same spawn cost at 13 ms and at 18.6 ms within one
session, and the suite's wall clock moved from 4.2 s to 6.4 s and back with it, on
identical code. **The spawn count is the honest measurement; the seconds are
weather.** For the record, per test the cured suite is *cheaper* than the one it
replaces: 51 cases at ~1.5 s was ~29 ms each; 114 at 4.61 s is ~40 ms each — but
the old number was measured on a machine state I can no longer reproduce, so
treat that comparison as indicative and not as evidence.

What I already did to get here, and it is most of a 2× win: one template
repository built once and `copytree`d per case instead of `git init` + `add` +
`commit` forty times; `counts_at` no longer spawning `git show` for a path that
`git ls-tree -r` has already said is absent; `handoff_log` no longer spawning
`git diff` for a file the porcelain says is untouched; and several display
assertions moved off the full `cmd_status` path onto the function under test.

**What it would take to reach 1.5 s: dropping coverage.** The remaining cost is
one `git` process per real question asked of a real repository, and the brief
required more of those, not fewer. I would rather hand you 114 cases in 4.6 s than
70 in 2 s, and I am telling you the number instead of quietly meeting the target.
If the gate cannot afford it, the cheapest real cut is `TestTheCheckRowsCanGoRed`
and `TestTheHandoffLogIsReadNotOnlyWritten` sharing one `verify_rows` result per
class — about 1.2 s, at the cost of every case in those classes failing together
when one thing breaks.

**2. `--selftest` still covers only `verify`.** It says so, in its own output, in
`SELFTEST_UNCOVERED`. Closing it would mean giving `status`, `pause` and `resume`
row-shaped verdicts a self-test could inspect, which is a redesign of those
commands, not a fix. The suite is what doors them.

**3. Devin environment detection.** Unverified, not implemented, marked. See above.
It takes one line and one `env | sort` from inside a real Devin Desktop build.

**4. `resume` does not fail when it cannot write its entry.** It prints
*"NOT RECORDED — ... the next hand will not see that you picked the pen up"* and
keeps `status`'s exit code; under `--json` it now returns
`handoff_log_entry: {"written": false, "error": ...}`. I chose that so a
read-only clone does not red for a reason that has nothing to do with the
campaign's state, and named it as the one place I did not take the restrictive
side so it could be overruled. **A door drove it on a read-only clone and did NOT
overrule it** — it found the failure loud and named, and concluded that reddening
there would be defect 5 in a new costume. It overruled the `--json` half instead,
which was silence rather than a judgment call. That half is cured in 11b.

**5. I did not exercise the cured tool against the real repository.** `status`,
`verify` and `resume` all run `git status --porcelain`, which takes the index
lock, and the real repository has an uncommitted landing in it. Everything was
proved against throwaway repositories and against the real `session/STATE.toml`
read as a file. **`verify` has never been run against the real tree by me.**

**6. `copilot` has no detection rule and no recorded reason.** Same class as
Devin; I had no evidence and did not invent any.

**7. Every OTHER `--json` path is now driven, but I found that out by being
told.** After 11b I checked the rest: `status --json`, `verify --json`,
`docket --json`, `doctor --json` and `pause --json` all reach the same work their
prose paths do, and the suite exercises each. That is now true; it was not
something I had verified before a door found the one place it was false.

---

## FILES THAT ARE NOT MINE AND ARE NOW WRONG — for routing

**`exchange/THE_HANDOFF.md` line 2035 — this paste now REFUSES:**

```bash
python3 tools/session.py pause --in-flight "the maker holds route/apply.py; the door is out"
```

It exits 1 with *"--in-flight was given but --kind was not."* It must become
`… --kind door` (or `arc`). **This is in a boot document; a resuming hand will run
it and be stopped.** Highest priority of the four.

**`exchange/THE_HANDOFF.md` line 1944 — this sentence is now the weaker half:**

> "`--selftest` falsifies a row it has just watched pass and requires that row to
> turn red, because a check that cannot fail is not a check (§5.4)"

That is the sentence the verifier named. It should describe both halves and say
what `--selftest` does not cover.

**`exchange/THE_HANDOFF.md` line 2049 — superseded, not wrong:** *"Read
`session/HANDOFF_LOG.md`'s last entry beside it"*. `resume` now prints it.

**`exchange/THE_HANDOFF.md` line ~1950 — the exit-code line is now incomplete:**
*"`0` clean · `1` drift or a refusal · `2` a broken instrument."* Still true as
far as it goes; `status` returning 1 for an *absent* state file and 2 for an
*unparseable* one is new and worth naming.

**One correction to my own brief.** It said *"`START_HERE.md` and the eight
adapters also fail to name the file."* **That is no longer true, and I checked
rather than repeating it.** `START_HERE.md` names it twice (lines 31 and 34) and
eight of the nine adapters name it — `aider` 2, `bare-terminal` 2, `claude-code`
1, `codex` 2, `copilot` 1, `cursor` 1, `generic` 1, `windsurf` 1. **The one that
does not is `devin.md`**, which is a pointer and correctly carries nothing but the
pointer. The adapters maker appears to have fixed this while I worked. Nothing to
route.

---

## THE PERSON-DATA REGISTER — routed in on the critical path

**What was wrong.** `_false_repository()` committed its falsified git fixture
under a `user.email` whose domain sat at a RESERVED TLD — the `.invalid` TLD,
reserved by standard and registrable by nobody. The address was therefore
unimpeachable as fiction. It was still OUTSIDE THE REGISTER, which admits four
domains and does not admit that one, so `pii-lint` fired.

**The fix, one token:** the local part is unchanged and the domain moved inside
the register, to `example.edu`.

I read the register from its source rather than taking it from the routing
message. `packages/spine/tests/test_fictional_register.py` imports it from
`packages/spine/pii.py:45`:

```python
ALLOWED_DOMAINS = (b"example.edu", b"example.com", b"example.org",
                   b"example.net")
```

`example.edu` matches the identity the suite has always used for its own
throwaway commits (`t@example.edu`), so the two fixtures now agree.

**AND THIS DOCUMENT DOES NOT CARRY THE VALUE EITHER.** The passage above names
the violation by its CLASS — an address at a reserved TLD, outside the four the
register admits — and does not reproduce it. **The first draft of this report did
reproduce it**, three times, while explaining why it had to go, and the check
argued for two sections below refused a landing over it within a minute of being
wired into the pre-landing window. The document about removing the violation
carried the violation.

The general rule that class needs, stated here because tonight produced three
instances of it: **a document about a person-data violation names the class and
the cure, never the value.** The register's own guard already holds itself to
exactly this — its failure names the file and prints no address, and its comment
says why: *"A guard whose RED prints the address it found copies the leak into
the CI log, into the terminal scrollback and into whatever record quotes the
run."* A report about that guard that quotes what the guard forbids is the same
defect one level up. The exact bytes are in the repository's history and in the
conversation that produced them; they are the one part of the passage that
carries no information a reader needs.

I was offered the alternative of withholding this report, on the ground that a
record which cannot quote what it fixed is not worth landing, and I declined it.
The passage keeps everything a reader uses: the reserved TLD, that the address
was unimpeachable as fiction and outside the register anyway, the four admitted
domains read from `packages/spine/pii.py` rather than from a routing message, and
the cure being to move inside rather than widen. What it loses is a string this
report itself argues must not travel. A report that could exist only by forcing
the widening it argues against would not be a better record; it would be a
self-refuting one.

**I did not widen the register.** The founder ruled the narrowest pin on this
question and refused two wider ones; and on this instrument's own reasoning,
`ALLOWED_DOMAINS += (b".invalid",)` would exempt every future address under a
whole TLD to spare one fixture. Moving inside the register costs one character.

**The sweep of my own files, done with the repository's own patterns rather than
with my eyes** — `EMAIL`, `PHONE`, `ALLOWED_PHONE` and `registered_email`
imported from `packages/spine/pii.py`, which is the same rule the gate runs:

```
tools/session.py                emails=['selftest@example.edu']  BAD=[] | phones=[] BAD=[]
test_session_tool.py            emails=['t@example.edu']         BAD=[] | phones=[] BAD=[]
session/STATE.toml              emails=[]                        BAD=[] | phones=[] BAD=[]
TOTAL VIOLATIONS IN THE FILES I OWN: 0
```

Both interpreters green afterwards, and `--selftest` still builds and commits its
falsified repository under the new identity: `SELFTEST OK`, exit 0.

**THE GUARD RUN, TWO-SIDED, AGAINST A TREE CONTAINING THIS REPORT.** Not a
predicate call — the real test, in a real tree. Built read-only with
`git archive HEAD | tar -x` so the repository with its uncommitted landing in it
was never written to, 692 files, with this report placed at
`evidence/makers/cure-instrument-report.md`:

```
$ python3 -m unittest packages.spine.tests.test_fictional_register
Ran 8 tests in 2.888s
OK

$ python3 -m unittest packages.spine.tests.test_pii
Ran 14 tests in 14.877s
OK
```

And the same tree with the first draft's address pasted back into this file, so
the green above is shown not to be vacuous:

```
- ['evidence/makers/cure-instrument-report.md']
+ [] : these files carry an EMAIL ADDRESS outside the fictional register — the
      repo is T0 and NO real person-data may appear in it, in a fixture least of
      all. The value is deliberately not printed
Ran 8 tests in 2.954s
FAILED (failures=1)
```

Restored, green again. Note what the guard's own failure does and does not print:
it names the file and withholds the value. That is the rule this report now
follows.

### Should `verify` catch this class itself? My answer is NO, and I did not build it

The pull is real — ten minutes of gate against under a second of `verify`. I am
still against it, on three grounds, the third of which I think is decisive.

1. **It is lint, not an invariant.** `verify` asserts things that must be true of
   any healthy tree at any commit — a path exists, a pin matches, a mirror holds.
   "no file anywhere carries an unregistered address" is a scan of every byte in
   the repository, and it grows with the tree rather than with the campaign's
   structure.
2. **It would need a second definition of person-data.** `session.py` is standard
   library only and must run from a bare clone with nothing on the path, so it
   cannot `import packages.spine.pii`. It would have to carry a COPY of `EMAIL`,
   `PHONE` and `ALLOWED_DOMAINS`. The register's own docstrings are written
   against exactly that: *"DERIVE, NEVER ENUMERATE"*, *"one regex changed is
   changed for both"*. A copy in `session.py` is a second rule that can drift
   from the first, and the drift would be discovered by the ten-minute gate
   anyway — so the copy buys speed and pays with a fork in the definition.
3. **The failure mode is wrong for this instrument.** A drifted copy would print
   `PASS` on a file the gate then reds, or red on a file the gate passes. Either
   way `verify` would be telling a resuming hand something about a rule it does
   not own. That is the shape of every defect in this report.

**Where the boundary belongs instead:** the cheap check already exists and is
already in the right place. `python3 -m unittest packages.spine.tests.test_fictional_register`
runs in the same second `verify` does, needs no database and no container, and
runs THE rule rather than a copy of it. If the aim is to catch this before a
ten-minute gate, the fix is one line in the pre-landing sequence, not a new
predicate in `session.py`. I would put it there and leave `verify` holding
invariants.

---

## MY OWN ERRORS

Every claim I made in the course of this work and then had to correct.

**1. "killed by 0 case(s)" — I reported all four routed mutations as unkilled.**
My first mutation run printed, for each of M1–M4:

> `Ran 104 tests in 4.192s` / `killed by 0 case(s):`

That was **my harness, not the suite.** Python 3.14 colourises unittest output and
my parser matched on `FAIL: ` and `OK` at the start of a line, which the escape
sequences prevented. Every one of the four *was* killed. Corrected by setting
`NO_COLOR=1`/`PYTHON_COLORS=0` in the subprocess environment and re-running. This
is my own standing law — *"a count I wrote the script for needs a door like any
finding"* — broken on the first try, again.

**2. I ran the mutation battery against the shared working file.** `mutate.py`
wrote a mutated `session.py` to
`build/arch/tools/session.py`, ran the suite, and restored it — a four-second
window per mutation, twenty-two times. **The coordinator measured `status` during
one of those windows and re-reported defect 3 as live**, quoting output that is
exactly what mutation `M2-always-reassuring` produces. Their measurement was
correct; the file they measured was mine and was deliberately broken at that
instant. I re-measured, confirmed the cure was live, and moved the entire battery
onto an isolated copy under the scratch directory. This is *"no tree edits while a
landing is in flight"* — I broke it against another agent's read. **It cost a
round trip and it could have cost a wrong ruling.**

**3. I shipped the weaker cure for defect 3 and called it done.** My first fix
guarded the empty-`signals` fallback the way the sibling site is guarded. The
coordinator pointed out that *"a row labelled `measured` that can ever carry a
default is mislabelled, because the label is the claim."* They were right and I
had stopped one rung short. The default is now deleted from the file and a test
enforces its absence.

**4. My cured suite did not kill `bad = 0`.** After writing tests for all twelve
defects I asserted, in effect, that the check machinery was doored. Mutating my
own cure showed that *verify always passes* ran fully green. Corrected by
`TestVerifyVerdictAndTally`.

**5. My cured suite stopped killing `--untracked-files=all`.** The double-pause
failure that motivated that flag was exposed by a fixture whose `session/`
directory did not exist. When I replaced per-test `git init` with a template
repository — for speed — the template committed `session/`, the exposing condition
vanished, and `M19` went green. **A performance change silently deleted a
regression test's teeth.** Corrected by
`test_untracked_files_are_counted_one_by_one_not_collapsed`, which builds the
condition explicitly instead of relying on a fixture's side effect.

**6. I wrote a person-data violation into the instrument, did not catch it, and
then wrote it into the report about removing it.** `_false_repository()` committed
its git fixture under an address at a reserved TLD, outside the register. I
reasoned about the address being obviously fictional and never checked it against
the register the repository actually keeps — in a repository whose whole standing
rule is that no real person-data appears in it, *in a fixture least of all*.
Found by the coordinator's grep, not by me, and on the critical path: the landing
could not gate.

**Then I did it again, in this file.** The first draft of the section above
reproduced the address three times while explaining why it had to go, and was
refused by the very check I argued for in that section, within a minute of its
being wired into the pre-landing window. Twice in one hour I treated *"the
address is obviously fictional"* as the question, when the question is *"is it in
the register"* — and the second time I had already been told once. I have now
swept the instrument, the suite, the state file AND this report with the
repository's own patterns imported from `packages/spine/pii.py`, and run the real
guard against a tree containing this report. That is what I should have done
before writing the fixture.

**7. I cured finding 11 on the prose path and called it cured.** `cmd_resume`
returned above the append whenever `--json` was set, so the machine-readable path
— the one every harness that WRAPS this tool uses — wrote no entry and carried no
field saying it had not. I wrote the human path, watched it work, and never ran
the same command with `--json`. **The defect I was curing was "resume writes no
log entry"; I left exactly that defect standing on one of two paths.** Found by a
door, driven by me before I touched it, cured in 11b. The general shape is worth
naming: a cure that has a second exit has to be driven through both, and mine had
one from the moment I wrote it.

**8. Two assertions I wrote failed on text that had wrapped.** `"The measurement
wins"` and others landed across two lines of `_wrap` output. I know this — it is
one of my own recorded laws — and I wrote them line-naive anyway. Corrected with
an `unwrap()` helper applied to every assertion against wrapped output.

---

## FINAL SUITE OUTPUT

```
$ cd build/arch/packages/spine/tests
$ python3 -m unittest test_session_tool          # Python 3.14.3
..............................................................................................................
----------------------------------------------------------------------
Ran 114 tests in 4.609s

OK

$ python3.12 -m unittest test_session_tool       # Python 3.12.14
..............................................................................................................
----------------------------------------------------------------------
Ran 114 tests in 4.783s

OK
```

Instrumented, same code, same minute:

```
tests=114 failures=0 errors=0 skipped=0
git subprocesses spawned by the whole suite = 263
```

**Zero skips.** The suite it replaces reported one, permanently, on every machine.

Mutation battery, 24 mutations, whole suite run against each:

```
24 mutations applied · 24 killed · 0 survivors
```

## FILE FACTS

```
$ wc -l build/arch/tools/session.py build/arch/packages/spine/tests/test_session_tool.py
    2844 build/arch/tools/session.py
    1677 build/arch/packages/spine/tests/test_session_tool.py
    4521 total

$ shasum -a 256 build/arch/tools/session.py \
                build/arch/packages/spine/tests/test_session_tool.py \
                build/arch/session/STATE.toml
c32db63ecb847a837b2982c960419d8c55ea6daa8c780dc430780b5f90fb320f  build/arch/tools/session.py
8e247a69a002a6c531ca10262a6e5d104fcd2e46a2d6756510e568f7f32db178  build/arch/packages/spine/tests/test_session_tool.py
418be9a81139639f9a2a4aa7f634d73dfa28c6e72a04a010df8386d6824d9ef7  build/arch/session/STATE.toml

# NOT ALL MINE: session/STATE.toml was modified at 21:27 by another hand while I
# worked. My [campaign] comment is intact and the file still parses under both
# TOML readers (the suite's real-state cases are green and did not skip), but the
# digest above covers an edit outside my block that I did not make and cannot
# vouch for.
```

`session.py` was 1979 lines and is 2844. It is standard library only; the imports
added are `tempfile` and nothing else.
