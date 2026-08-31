# DOOR RECORD — THE CENSUS TOOTH (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py`, built on the founder's ruling
*"Build it — the three shapes."* A guard deriving footprints, edge inventories
and site counts instead of trusting prose.

**The discipline:** maker ≠ checker. The door ran every published proof, then
drove shapes the maker did not try — and that is where it found the artifact.

---

## THE VERDICT

**REFUSE.** *"The artifact does what it claims on every proof it PUBLISHED; it does not do what it claims when I drive shapes it did not try. Five of those are silent wrongness in a truth-tooth, which the brief itself rules fatal. One prose measurement — the one justifying a deletion — does not reproduce."*

### FATAL — the deriver answers wrong rather than saying it cannot

**F1 · `files ref=<rev>` splits git output on whitespace, so one path with a space becomes several.** Same commit: `ref='worktree'` → 6 correct paths; `ref='HEAD~1..HEAD'` → **9**, including `'arrow'`, `'with'`, `'space.py'`. A range footprint **inflates silently**, and the two modes disagree on member format so the same census flips OK↔RED by which form you name.

**F2 · `files ref=<merge commit>` derives the EMPTY SET, silently.** `git show --name-only --format=` suppresses the diff for merges and exits 0. A census declaring `= 0` grades **OK**; an honest declaration reds. Dormant here (squash merges) — fires on the first merge, branch, or other repo.

**F3 · `ast kind=set` returns the FIRST binding and cannot see `|=` or a later rebind.** `EDGES = frozenset({'a','b'}); EDGES |= {'c'}` → 2, truth 3. `DUPES = {'q','q','r'}` → 3 members, truth 2. **This is the deriver the docstring calls "the census a grep provably lies about"** — for `_ACTS` and `_SERVES`, the exact edge tables `protect.py`'s cured sentence rests on. Correct today; the day `_ACTS` widens with `|=`, the census keeps printing OK at the old number. `SetComp` and `BinOp` both raise `Unrunnable` correctly, proving the shape was available and not reached.

**F4 · `ast kind=calls` under- and over-counts in one answer.** It counts `other.target_fn()` — a different module's function — while missing `ra()` (imported `as ra`), `cb = target_fn` (a reference), and `functools.partial(target_fn)`. An *"every production caller of X"* census — four of the fifteen AMBER hits — can be wrong in both directions at once.

**F5 · THE UNNAMED SEVENTH LIMIT, and its refusal states a falsehood about the tree.** Every deriver *and the sweep itself* index through `repo_files()`, which keeps only `TEXT_EXTS`. Nothing in the docstring, the ledger, or the RUN block says so. Consequence: `grep re="aws_" in="*"` → 4 files, truth 4 **plus 129 `aws_` lines in `.tf`**; and `grep re="resource" in="*.tf"` refuses with ***"matches no file in the tree"*** — **which is false. There are twelve `.tf` files.** *"The tooth blames the repo for its own blindness, and tells a maker the entire Terraform lane does not exist. In a file whose thesis is 'a number is measured or it is remembered,' a refusal that misattributes its own limit is the one species that must not appear."* Third face: a `CENSUS` in a `.tf`, `.toml`, `.html` or `Dockerfile` is never scanned, and the ledger prints `files scanned 558` with no denominator.

### SEVERE

**F6 · One `{**A, …}` dict named by a census kills the whole run.** `_ast.unparse(None)` raises `AttributeError`; `run_spec` converts only `TypeError`. No ledger, no other census graded — against `Unrunnable`'s own docstring: *"a census that cannot run is a census that lies by saying nothing."*

**F7 · A half-matching `CENSUS` is silently dropped — there is no MALFORMED class.** Nine forms written, **five graded, four vanished with no finding**: `= 1,200` → *declares 1*; `= ~~16~~ **32**` → dropped; `= **32**` → dropped; split across a code fence → dropped. *"A typo'd census is indistinguishable from no census — in a tool whose entire premise is that an unmeasured claim must announce itself."*

**F8 · The flattener cannot see `~~strikethrough~~`, and this campaign's correction law REQUIRES struck text to stay in the file.** Both directions wrong: a fully struck census grades live and reds forever; a struck-and-corrected number — **the house idiom, used in §11, in `protect.py`, and in the 47-route paragraph** — is dropped entirely.

**F9 · THE MEASUREMENT THAT JUSTIFIED A DELETION DOES NOT REPRODUCE, AND THE DELETION WAS WRONG.** Claimed: *"65 live hits of which the sampled twenty were twenty false positives."* Re-derived with the stated regex: **51 hits** (or 132 with words). Two independent samples (35 hits) are **overwhelmingly TRUE positives** — *"**Change:** 6 files"* · *"**Change:** 5 files (worker.py, escalation.py, …)"* enumerated · *"19 files, 4 sabotages RED"* · *"111 files at build-measure"* · *"78 emails matched across 60 files"* · *"36 files were read where 66 exist"*. **The door judged 19 of 20 genuine.**
And the dispositive part: **two of those hits are the tool's own headline live finding** — `ROAD_WALK_HANDOFF`'s *"226 tests across 9 files"* and `3_Engineering.md`'s *"226 witnesses across 9 files"*. ***The class deleted for being pure noise would have surfaced, automatically, the single drift the maker found by hand while writing the docstring that deletes it.*** The maker's own quoted false positive, *"two paths compete"*, **does not match the regex it reports** — there is no `files` in it.

### MODERATE

**F10 · The SITES class had a clean core and went out with the noise.** `\b<n> call sites\b` → **11 hits, ZERO false positives**, every one naming a function and a count `ast kind=calls` derives. The maker found a narrowing filter for INVENTORY (the backtick) and kept it; for SITES it deleted at the first bad number instead of narrowing. *"Inconsistent method, and the discarded half was the signal."*

**F11 · The self-test's git isolation misses the call that matters.** `env=` is passed to `git init` only; `_git()` inherits the user's config. With `status.showUntrackedFiles=no`: **3 self-test cases FAIL** — and in the sweep it is **silent**, dropping every untracked path (10 of 32 here).

**F12 · The AMBER "zero false positives" counts struck and preserved-history text as positives.** Two of fifteen hit on text the maker's own hand **struck through and replaced**; four more are explicitly preserved history under *"The original entry, kept for the record:"*. ~27% is structural noise that can never be cured in a house whose law is *keep the old words struck*. The honest signal is eleven.

**F13–F16 · MINOR** — `arrow -> name.py` returns a nonexistent path; C-quoted paths undecoded · `= 1,200` parses as 1 · the AMBER suppressor silences every claim within 600 flattened chars · the docstring lists **seven** limits, not six.

---

## VERIFIED TRUE — the door's own outputs

**All three published runs reproduce**: `--self-test` **26 ALL PASS** · sweep `RED 0 · AMBER 0 · censuses 0 · 558 files` · `--loose` **15**, exactly as claimed.

**All three bite-proofs bite, re-derived against the real tree**: §11's 13 → *declares 13, derives 32* · the close → *declares 30, derives 32* · the `_SERVES` appositive → `OMITS ['…/notify/reassess.py']` · `console_api.py` **32 today, 29 at `79f5665`** (the door re-parsed the old commit itself) · the corrected 47 reproduces as three censuses all OK.

**Both live findings verified**: `npx vitest run` → **10 files / 253 tests**; `Holds.test.tsx` alone **27**; **253 − 27 = 226, exact**; nine `*.test.tsx` at `0500271` via `git ls-tree`, ten now — **honest drift, not false at birth**. Both §22 paths mtime-unmoved, absent from `git status`, `check_pins` → **§22 seal ✓ intact (5 blocks)**.

**Every one of the fifteen AMBER claims re-derived and all hold today** — `_ACTS` 5 · `_SERVES` 2 · `NOTICE_IN_FLIGHT` 3 · the four writers of `spine.notices.state` complete · `run_pipeline`'s callers matching the test's own `known` set · **the four-edges census hunted hard and surviving**. *"I could not find one that does not hold. But the maker asserted fifteen on four derivations — an unmeasured claim about a measuring tool."*

**Both design refusals are RIGHT**: not deciding what an arc is (*"a tooth that guessed arc membership from mtimes would have been the seventh failure, not the cure"*), and living beside `check_cites.py` — verified **byte-identical**, sha unchanged, ledger exactly **RED 0 · AMBER 123 · files 6 · banners 148**.

**Hygiene clean**: `~/.gitconfig` mtime identical before and after every run including a hostile-config drive; stash 0; reflog unchanged; no self-test directory survives; the sheet read-not-written, confirmed by clock.

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**Would this tooth have caught the six rounds it was built for? Partly, and the part it misses is the part the founder's finding was actually about.**"*

*"It catches the three it was reverse-engineered from… But every one of those catches requires a maker to have ALREADY written the census in the declared form. The measured pattern was not 'makers wrote censuses that turned out false' — it was **'every claim that was only an appositive was the one that broke.'** An appositive is by definition the sentence nobody thought to instrument. **A tooth that grades only declared censuses grades exactly the claims a careful maker was already careful about.** Its RED half over this entire 558-file tree finds ZERO, because there are zero declarations — and its own arithmetic proves the gap: the AMBER half already shows fifteen undeclared inventories, and F9's re-derivation shows another ~50 undeclared footprints and ~50 site counts that the deleted reporters would have surfaced. **The half that was measured and kept found nothing; the half that was measured and deleted was, on my re-derivation, the half that worked.**"*

*"**The severity law is also inverted against its own thesis.** RED for the declared, AMBER for the undeclared — so the maker who DOES the work carries the fatal risk and the maker who writes an appositive gets a docket entry. **The incentive that produces is the sixth round again.**"*

---

## DISPOSITION (the orchestrator's)

**The census tooth does not land tonight.** F1–F5 are silent wrongness in a
truth-tooth; F9 restores a deleted class on a re-derivation; and the severity
inversion is a design fault, not a defect list. The door's own estimate — *"a
night's work, not a rebuild"* — is adopted, and the cure round is dispatched
with the inversion named as its first charge: **the undeclared claim is the one
that breaks, so it cannot be the softer class.**

**The other three arcs are not held hostage to it.** The loop-closes arc, the
strike, and the corpus/turn tooth are cured and land in sequence, with the
census tooth's file declared held by name until its own cure clears.

**And the door's closing is the campaign's lesson, not this file's:** an
instrument that only measures what someone chose to declare cannot reach the
failure mode it was built for. That is true of the census tooth, and it is
worth asking whether it is true of anything else here.
