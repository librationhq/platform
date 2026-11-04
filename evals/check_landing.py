#!/usr/bin/env python3
"""check_landing.py — THE DETERMINISTIC LANDING CHECKER (ruling 16 of 2026-09-12).

WHY THIS FILE EXISTS, in the founder's own selected words (ruling 16,
`exchange/RULINGS_2026-09-12.md`): *"A script in CI enforces the mechanical
invariants the door was actually reliable at: no sealed path touched,
append-only files really append-only, trailers present, every digest a text
claims matches the file it names, the person-data guard clean. Free, instant,
deterministic, and it works when your subscription does not. The AI read stays
advisory for the judgment a script cannot make."*

Those five are the first five checks below, in that order. A sixth follows
them: the T3 trail check, which holds `exchange/T3_TRAIL.md` (the interim log of
3_Engineering.md:2248, kept in this repository) append-only and chained, and
refuses a governed change that brings no trail row. It is not one of ruling
16's five. It arrived the way rulings 64 and 89 make every checker change
arrive, logged in the checker register and read by two doors. Beside the six
this file carries one more entry point, `--message FILE`, which reads a
declaration out of a commit message; it is not a check of the range.
A judgment a script cannot make belongs to `tools/door.py`, which is a reader
whose findings are evidence. Its verdict is not an APPROVE a merge waits for —
ruling 12 of 2026-09-12 set `required_approving_review_count` to 0. What a
refusal is instead is ruling 28 of 2026-09-13: a checker that judges and refuses
"always blocks, with no override below him", while one that cannot judge "is
recorded as could-not-judge and does not block, provided the oracle is green and
at least two checkers that built none of it signed", and a could-not-judge "may
never be written as an approval". That binds the hands that merge; it says
nothing about what GitHub enforces at the merge.
Rulings 27 and 28 are recorded in `exchange/STANDING_AUTHORITY.md`, which is
where every later mention of them in this file can be retrieved.

  python3 evals/check_landing.py --base <sha> --head <sha>

  exit 0  every check clean — OR the checker COULD NOT JUDGE, recorded loudly
          and never written as an approval (ruling 28 of 2026-09-13)
  exit 1  REFUSED — for example, a check found a defect, the pull request broke
          this checker itself, or the tree at either end lists one path twice

`.github/workflows/door.yml` runs this program with a bare `run:` and reads only
its status; `scripts/land.sh` calls the `--message` entry point and classifies 0,
1 and everything else by shape.

RULING 28 OF 2026-09-13 IS THE WHOLE DISPOSITION, in the option he selected:
*"Record it, don't block."* A checker that **cannot** judge is recorded as
could-not-judge and does not block, provided the oracle is green and at least
two checkers that built none of it signed; a checker that **does** judge and
refuses **always blocks**, with no override below him; and the two may never be
conflated, nor a could-not-judge ever written as an approval. So every condition
that stops this program is asked ONE question: CAN THE PULL REQUEST UNDER TEST
CAUSE THIS?

  * ONLY THE ENVIRONMENT CAN — a `git()` call does not answer, the base sha was
    never fetched into this checkout. The checker cannot judge. Exit 0, with the
    record printed in the check's own output and a `::warning` line under
    Actions. Not an approval; the text says so. `check_trail`'s ceiling states
    where a pull request can reach this all the same.
  * THE PULL REQUEST CAN — it deleted or broke `tools/session.py`, so the
    definitions cannot be read; it added a submodule and then claimed a digest
    of it; its own head is unreachable from its own base. That is not an
    inability, it is THIS CHECKER JUDGING THAT THE PULL REQUEST BROKE IT, and a
    judgement that refuses always blocks. Exit 1. A checker that exits 0 when
    the pull request deletes its definitions file is not recording an inability,
    it is a bypass.

AN UNEXPECTED EXCEPTION IS EXIT 1, NOT EXIT 0, and that is measured rather than
cautious. Two added bytes of invalid UTF-8 in any file make `git()`'s
`text=True` raise `UnicodeDecodeError` before the first check prints a line.
"Unexpected" means the cause is UNKNOWN, and
a cause this program cannot name is a cause it cannot certify as environmental.

ONE DELIBERATE NON-REFUSAL is a digest claim naming a path that does not
exist at head: that is reported NOT CHECKABLE by name and does not refuse,
because landed reports legitimately carry digests of files outside this
repository (the campaign directory's own build trees), and refusing those would
red history that was lawful when it landed.

A PATH FROM GIT IS HANDED BACK TO GIT AS A PATHSPEC, WHERE A LEADING `:` IS
MAGIC — which is why `GIT_LITERAL_PATHSPECS` is set below. Same family as `-z`
and `--no-renames` below: git answers correctly, and the answer is then fed back
through a parser nobody meant to invoke.

AND THE SWITCH ALONE IS NOT ENOUGH. `GIT_LITERAL_PATHSPECS` disables pathspec
MAGIC; it does not disable git's REPOSITORY-CONTAINMENT check. Under it, and
without `pr_path()`'s validation, `Landing-Append-Only: ../outside.md` — one line
the pull request writes into its own message — would make `git diff` exit 128
with `is outside repository`, so `git()` would raise and the program would stop;
`/etc/hosts`, `a/../../outside.md`, `..` and a comma list whose second member
escapes would take the same path. A commit doing this while editing the sealed
`AGENTS.md` would have a REFUSED from `check_sealed` already computed at that
point. THREE THINGS CLOSE IT, and no one of them is
trusted alone:

  1. A REFUSAL ALREADY COMPUTED SURVIVES ANY LATER INABILITY. `run()` appends to
     `results` one check at a time; if a later check raises, whatever was already
     refused is printed and the run exits 1. A checker that later discovers it
     cannot judge something ELSE has not unjudged what it judged.
  2. NO PULL-REQUEST PATH REACHES GIT UNVALIDATED. `pr_path()` requires a
     relative path, no `..` component, no leading `/`, and membership in the
     tree at base or head. A value failing it is a REFUSAL, never a
     could-not-judge — the pull request wrote it.
  3. `git()`'s CLASSIFICATION IS CONDITIONAL AND SAYS SO. A git failure is
     the environment ONLY because every argument reaching it is a sha from the
     command line or `rev-list`, one of `ALWAYS_APPEND_ONLY`'s two paths, or a
     path `pr_path()` passed, and within `check_trail`'s ceiling.

THE SINGLE DEFINITION, NEVER A SECOND COPY. The sealed set and the never-open
patterns are read from `tools/session.py`'s `SEALED`, `NEVER_OPEN` and
`NEVER_OPEN_SUBSTR` — the constants §2.1 and §2.2 of `exchange/THE_HANDOFF.md`
describe. A list re-typed here would be a mirror, and a mirror cannot refuse:
that is the lesson `evals/check_pins.py` records about its own §22 relation,
which moved both sides of its own comparison and printed green five times.

WHY THE TRAILER RULE EXEMPTS HISTORY, AND WHY THE EXEMPTION IS A SHA.
The rule begins somewhere, and a checker that demanded a declaration of history
would refuse nearly all of it: measured at `main` = `92c19335` with
`git rev-list`, one commit of the 740 reachable there carries a `Landing-Basis`
trailer, and that one is `BASIS_EPOCH_COMMIT` itself. So a commit is exempt if
and only if it is an ANCESTOR of `BASIS_EPOCH_COMMIT` — already in history when
the rule began. The test is where a commit sits in the graph, never what it
carries.

KEYING THAT ON A DATE IS A COMPLETE BYPASS, and this file says so rather than
leaving a reader to find out. `--format=%ad` is the author date, which the
committer writes; a date window waives the trailer check AND the sealed-path
check together for anyone who sets `GIT_AUTHOR_DATE`. The sealed-path check now has no window at all, and
the trailer exemption is a question about ancestry, which no pull request can
make true of its own commits.
"""
from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import importlib.util
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# THIS PROGRAM DOES NOT WRITE INTO THE TREE IT IS MEASURING. `load()` imports
# up to FOUR repository modules by path — `tools/session.py`,
# `packages/spine/pii.py`, WHENEVER CHECK 5 IS REACHED
# `packages/spine/tests/test_fictional_register.py` through `exemptions()`,
# which this program's own person-data line names in its output, and, when
# check 6 is reached and the range's head carries `exchange/T3_TRAIL.md`,
# `evals/t3_trail.py` (a governed path with no trail at head, a deleted
# trail, a `SEALED` that `sealed_at` refuses, and a head whose executed
# `SEALED` and its first plain assignment differ, are refused before that
# load).
# The first three are the subject of the rest of this comment. Not every run:
# `run()` breaks the loop on a raised `CannotRun` or `Refused`, so a range that
# raises before check 5 never loads the third module; a check that RETURNS
# `(False, …)` does not stop it. The third module is not inert:
# it imports `unittest` and the person-data guard again at module level. An
# ordinary import leaves a `__pycache__/*.pyc` beside each of the three. `.gitignore` hides those, so the
# landing control's binding never sees them and this is hygiene rather than a
# defect. A checker that disturbs its own subject is one measurement away from
# explaining an anomaly it caused.
sys.dont_write_bytecode = True

# A PATH IS NOT A PATHSPEC, AND GIT PARSES THE SECOND. Two git calls below take
# a path after `--`: `check_append_only` takes one the PULL REQUEST writes into
# its own `Landing-Append-Only` trailer, and `added_lines` takes one git itself
# reported from `--name-only -z`. Either may begin `:`, which git reads as
# pathspec MAGIC — `:(nosuchmagic)x` is `fatal: Invalid pathspec magic`, exit
# 128. `GIT_LITERAL_PATHSPECS` is git's own switch for "this string is a
# filename": with it, the magic-named file is SCANNED by check 5.
# Set on the process rather than per call, beside the other
# standing fact about this process, so no git call can be added without it.
os.environ["GIT_LITERAL_PATHSPECS"] = "1"

#: The declaration ruling 13 of 2026-09-12 made the thing that replaces the
#: door's approving review. It is a GIT TRAILER — a key in the commit's last
#: paragraph — because `git interpret-trailers --parse` is the parser, and a
#: declaration git cannot parse is not machine-checkable. Measured on the five
#: commits `0358020`, `5cfa88f`, `08dd625`, `1990365` and `6bcfb75`: that parser
#: returned exactly ONE trailer on each (`Co-authored-by:`), because
#: `Claude-Session:` sat above a blank line and fell outside git's trailer block.
#: NAMED BY SHA, NEVER BY POSITION, because "the five commits landed before this
#: one" denotes a different set depending on where it is read — `eb18e296` is one
#: of the five at one base and not at another, and its one trailer is
#: `Landing-Basis:`, not `Co-authored-by:`. A count of commits "preceding the
#: base" moves every time `main` moves; five named shas do not.
BASIS_TRAILER = "landing-basis"

#: THE TRAILERS THE LAW MAKES SINGULAR, enforced by REFUSING what is outside the
#: form rather than by choosing which instance to read.
#:
#: A landing declares ONE basis.
#: `test_TWO_BASES_cannot_move_a_SEALED_path__FOUNDER_FIRST` and
#: `__UNATTENDED_FIRST` hold both orders shut.
#:
#: The cure is not a better choice of instance. It is that there is nothing to
#: choose: `read_basis` is the ONE reading checks 1 and 3 take, and a commit
#: carrying more than one is refused BY NAME in check 3.
#:
#: `landing-append-only` is deliberately NOT here: several of them are additive,
#: each one only ever declares more files append-only, and a stricter claim a
#: pull request makes against itself needs no refusal.
SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})

#: Optional. Names extra paths this landing declares append-only, beyond the
#: two every landing carries. Comma-separated.
APPEND_ONLY_TRAILER = "landing-append-only"

#: Append-only for every landing: `fix_plan.md` on §2.3 of
#: `exchange/THE_HANDOFF.md` and §4.7's first check, `session/HANDOFF_LOG.md` on
#: §10.2. Not a declaration — a standing fact about these two.
ALWAYS_APPEND_ONLY = ("fix_plan.md", "session/HANDOFF_LOG.md")

#: THE COMMIT THE DECLARATION BEGINS AFTER — a SHA, never a date. A commit is
#: exempt from the trailer requirement if and only if it is an ANCESTOR of this
#: one.
#:
#: THAT IS NOT THE SAME AS "ALREADY IN HISTORY", AND SAYING SO WOULD BE FALSE.
#: `main` moves past this pin: a commit landed after it is already in history
#: and is NOT exempt, which is the whole point — the rule binds everything from
#: here forward. Driven on `main` as it stands: `--base <tip>^ --head <tip>`
#: refuses check 3 for a tip that carries no declaration. Nothing in CI reaches
#: that range, because a pull request's own base is excluded from
#: `rev-list base..head`; it bites only a range reaching back past the base.
#: Re-pinning this forward would WIDEN an exemption and is the founder's act.
#:
#: A DATE HERE IS A COMPLETE BYPASS. `git log --format=%ad`
#: is the AUTHOR date, a field of the commit object written from
#: `GIT_AUTHOR_DATE` by whoever makes the commit. Driven against a date window:
#: edit the sealed `AGENTS.md`, declare no basis at all, set
#: `GIT_AUTHOR_DATE` to yesterday, and the program printed `✓ all five checks
#: clean` — both flagship controls waived by one environment variable.
#:
#: ANCESTRY IS NOT WRITABLE BY THE COMMITTER. A new commit cannot become an
#: ancestor of a commit that already exists; that would require it to be in a
#: history already written. `git merge-base --is-ancestor` is the whole test.
#: When the pin is not present in the repository being checked, NOTHING is
#: exempt — fail closed, never open.
BASIS_EPOCH_COMMIT = "eb18e296d91b619dfa7359eb26694c789e6d84c7"

#: THE SEALED CHECK HAS NO EXEMPTION WINDOW. The one historical
#: landing it was built to accommodate is identified by SHA, not by a window any
#: commit can enter: `6bcfb75` modified the sealed `AGENTS.md` under his ruling
#: 2 of 2026-09-12 (`git diff --name-status 6bcfb75^ 6bcfb75 -- AGENTS.md`
#: prints `M AGENTS.md`). A sha cannot be forged into this set by a pull
#: request; a date could.
SEALED_BY_HIS_WORD = frozenset({
    "6bcfb751a8ffd0bd950128a688f688070ad64a04",
})

#: The two lawful bases, and the whole vocabulary. `founder <date>` is his live
#: word with the date he gave it; `unattended` is the hand acting under ruling
#: 19 of 2026-09-13. Free text may follow either; the prefix is what is parsed.
BASIS_FORMS = re.compile(r"^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)")

#: A session trailer by SHAPE, not by name: `Claude-Session`, `Codex-Session`.
#: §4.9 of `exchange/THE_HANDOFF.md`: *"Codex runs carry Codex's own
#: attribution; keep the shape, change the name."*
SESSION_TRAILER = re.compile(r"^[a-z0-9]+-session$")

ATTRIBUTION_TRAILER = "co-authored-by"

#: `<sha256>  <path>` — `shasum -a 256`'s own output line.
#: ponytail: this one shape only. A bare `sha256 <hex>` names no file and
#: cannot be checked at all; the shell idiom `shasum -a 256 F | cut -c1-16`
#: names one but is a script, not a claim. Add a pattern here if a landed text
#: ever starts claiming digests in a second shape.
DIGEST_CLAIM = re.compile(r"^\+([0-9a-f]{64})  (\S+)$")


class CannotRun(Exception):
    """THE ENVIRONMENT stopped the checker — `git` did not answer, or the base
    sha is not in this checkout. Nothing a pull request contains can cause it,
    within the ceiling `check_trail` states, so this checker CANNOT JUDGE:
    recorded, exit 0, never an approval.

    THAT SENTENCE IS A CONCLUSION, NOT AN ASSUMPTION. It holds only while
    `pr_path()` stands between every pull-request-authored path and git:
    `GIT_LITERAL_PATHSPECS` does not close git's containment check. If a new
    caller ever hands git an unvalidated value, this class is the wrong one for
    its failure and `Refused` is the right one."""


class Refused(Exception):
    """RAISED FOR WHAT THIS PROGRAM CANNOT READ OR WILL NOT TAKE: definitions it
    reads out of the tree that are missing or will not load, or a range, a path,
    a commit, or a tree or an object at either end. That is a judgement and not
    an inability, and a checker that judges and refuses always blocks (ruling
    28). Exit 1. The class does not say which end holds what it names or who
    wrote it, and not every message does: `pr_path`'s lines read the same for a
    name at either end."""


def pr_path(value: str, source: str, tracked: frozenset) -> str:
    """A STRING THE PULL REQUEST AUTHORED, CHECKED BEFORE IT BECOMES A GIT
    ARGUMENT. Returns it, or raises `Refused` naming what is wrong with it.

    WHY THIS EXISTS. `GIT_LITERAL_PATHSPECS` disables pathspec MAGIC. It does
    not disable git's REPOSITORY-CONTAINMENT check: without this function's
    validation, a landing that edits the sealed `AGENTS.md` under `unattended`
    — the exact act check 1 refuses — and adds
    `Landing-Append-Only: ../outside.md` to its own commit message would make
    `git diff` exit 128 with `is outside repository` and `git()` raise
    `CannotRun`, with `check_sealed`'s REFUSED already computed. `/etc/hosts`,
    `a/../../outside.md`, `..`, and a comma list whose second member escapes
    would take the same path.
    Literal pathspecs do not leave `git()` environment-only: magic is not the
    only way a pull request can make git fail.

    THE RULE IS THE ONE A PATH IN A GIT TREE ALREADY OBEYS: relative, no `..`
    component, no leading `/`, and actually present at base or head. A value
    failing it was written by the pull request, so it is a REFUSAL and never a
    could-not-judge — ruling 28 of 2026-09-13's two halves turn on exactly that.

    ponytail: membership in the tree, not a syntax opinion. `tracked` is the
    union of `ls-tree -r` at base and head, so a path this landing ADDS and a
    path it DELETES both pass, and nothing outside the repository can.
    """
    if not value:
        raise Refused("%s declares an EMPTY path" % source)
    if value.startswith("/"):
        raise Refused("%s declares %r, which is ABSOLUTE. A path in this "
                      "repository is relative to its root." % (source, value[:80]))
    if ".." in value.split("/"):
        raise Refused("%s declares %r, which carries a `..` component and can "
                      "name a file outside this repository; this program refuses "
                      "it by name, because the pull request wrote it."
                      % (source, value[:80]))
    if value not in tracked:
        raise Refused("%s declares %r, which is not a file tracked at base or at "
                      "head. A declaration naming nothing is not a declaration "
                      "this checker can enforce." % (source, value[:80]))
    return value


def git(*args: str) -> str:
    """A GIT THAT DOES NOT ANSWER IS THE ENVIRONMENT, AND THAT HOLDS ONLY BECAUSE
    EVERY ARGUMENT REACHING HERE WAS ALREADY DECIDED. Fifteen call sites,
    enumerated with `grep -n`, in two populations. TEN pass a sha that came
    from the command line, from git's own `rev-list`, or the pinned
    `BASIS_EPOCH_COMMIT`, which no diff can author. The eleventh is `trailers()`'s
    `git interpret-trailers --parse`, which passes NO sha at all: its input is
    the pull request's own commit message, on stdin. It is a direct
    `subprocess.run` that checks its own exit status and raises `Refused`, which
    is precisely why it is not routed through this function. Fifteen is the set
    reachable from `run()`, which is what this docstring reasons about;
    `read_message`'s own call carries its classification at its own site.
    Three pass a PATH back to git as a PATHSPEC or a rev-spec: `check_append_only`
    (`Landing-Append-Only`, the pull request's own trailer), `added_lines`
    (git's own `--name-only -z`) and `check_digests`'s `git show <head>:<path>`
    (filtered through `ls-tree` at head). The first two are run through
    `pr_path()` before they are used, apart from `ALWAYS_APPEND_ONLY`'s two
    paths; the third is a member of `tracked` by construction and its own
    failure already raises `Refused`. The fifteenth is `blob_at()`'s
    `git cat-file blob <sha>:<path>`, a direct `subprocess.run` like the
    eleventh: its sha is the command line's and its path is one of two constants
    this file names (`TRAIL`, `tools/session.py`), asked only when `ls-tree`
    at that sha lists it, and its failure raises `Refused`.

    `GIT_LITERAL_PATHSPECS` ALONE DOES NOT MAKE THIS RAISE ENVIRONMENT-ONLY.
    That switch closes pathspec MAGIC; it does not close repository CONTAINMENT.
    Validation, not the switch, is what
    makes this raise classifiable — and `run()` keeps a refusal already in
    `results`, so this classification is not the only guard.

    ARGUMENTS ARE NOT ALL GIT READS. It also reads files of the working tree,
    the pull request's own, and `.gitmodules` was one that could fail a
    `git diff`; `run()` says why every `git diff` here carries the flag that
    stops that read. It reads the range's objects too, and `check_trail`'s
    ceiling states what it does on ones it cannot read.
    """
    p = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRun("`git %s` exited %d: %s"
                        % (" ".join(args), p.returncode, p.stderr.strip()[:300]))
    return p.stdout


def load(path: str, name: str):
    """Load a repository module BY PATH, the way `tools/session.py` loads the
    person-data guard: the file in this tree is the definition, never whatever
    an installed package of the same name happens to be."""
    full = os.path.join(REPO, path)
    if not os.path.exists(full):
        raise Refused("%s is MISSING from this checkout. This checker reads "
                      "its definitions from the tree and will not guess them, and "
                      "a pull request that removes them has broken the checker "
                      "rather than found it unable to judge." % path)
    try:
        spec = importlib.util.spec_from_file_location(name, full)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as exc:                                  # noqa: BLE001
        raise Refused("%s WOULD NOT LOAD (%s: %s). Its module-level code is the "
                      "tree's own." % (path, type(exc).__name__, exc))
    return mod


def is_ancestor(a: str, b: str) -> bool:
    """Is `a` an ancestor of `b`? False on any git error — including a sha this
    checkout does not carry, which is why `run()` asks `is_commit()` FIRST. An
    absent base is the environment's doing and a reachable-but-not-ancestor pair
    is the pull request's, and this one boolean cannot tell them apart."""
    p = subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", a, b],
                       capture_output=True, text=True)
    return p.returncode == 0


def is_commit(sha: str) -> bool:
    """Does THIS checkout carry `sha` as a commit object?

    THE WHOLE POINT IS THE SPLIT IT MAKES. `is_ancestor(base, head)` returns
    False for two conditions ruling 28 puts on opposite sides: a base sha this
    checkout never fetched (the environment — a shallow clone, a `fetch-depth`
    too small; `.github/workflows/door.yml` sets `fetch-depth: 0` so the
    `checker` job does not have it, but a hand running this locally can) and a
    head the pull request's own base cannot reach (the pull request). Asked
    first, this separates them; asked not at all, the merge-blocking disposition
    of a CI fetch and of a `git replace --graft` defeat are the same one.
    """
    return subprocess.run(["git", "-C", REPO, "cat-file", "-e", "%s^{commit}" % sha],
                          capture_output=True).returncode == 0


def is_history(sha: str) -> bool:
    """Is `sha` an ancestor of the pinned commit — already in history when the
    declaration rule began? FAILS CLOSED: an unreadable pin, a repository that
    does not carry it, or any git error means NOT history, so the full rule
    applies. Nothing a pull request contains can make this true."""
    return is_ancestor(sha, BASIS_EPOCH_COMMIT)


def trailers(sha: str) -> list[tuple[str, str]]:
    """Every trailer of `sha`'s message AS GIT PARSES IT — which is the only
    reading that matters, and is not the same as "a line that looks like one"."""
    body = git("log", "-1", "--format=%B", sha)
    p = subprocess.run(["git", "-C", REPO, "interpret-trailers", "--parse"],
                       input=body, capture_output=True, text=True)
    if p.returncode != 0:
        # NOT DRIVEN HERE, AND SAID SO RATHER THAN IMPLIED. Six shapes a reader
        # can re-run — empty, a normal block, a `---` separator, 200 KB on one
        # line, invalid UTF-8, a folded value — exit 0 under `--parse`.
        raise Refused("`git interpret-trailers --parse` exited %d on %s."
                      % (p.returncode, sha[:12]))
    return normalise(p.stdout)


def normalise(parsed: str) -> list[tuple[str, str]]:
    """git's parse, turned into (key, value) pairs with the KEY LOWERCASED.

    The key is lowercased because git's trailer key is case-insensitive:
    `LANDING-BASIS:` and `Landing-Basis:` are one trailer to
    `git interpret-trailers`. This is the only place a key is normalised. Its
    readers are `read_basis` below, `check_trailers` for the session and
    attribution keys, and `run()` for the append-only trailer — each of which
    matches a lower-case key."""
    out = []
    for line in parsed.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out.append((k.strip().lower(), v.strip()))
    return out


def basis_values(parsed: list[tuple[str, str]]) -> list[str]:
    """EVERY `landing-basis` value, in the order git parsed them. `read_basis`
    refuses a message with none, and reads the one when there is exactly one."""
    return [v for k, v in parsed if k == BASIS_TRAILER]


def well_formed_basis(v: str) -> bool:
    """`unattended`, or `founder <YYYY-MM-DD>` with a date that EXISTS.

    THE SHAPE IS NOT THE CHECK. `BASIS_FORMS` fixes the shape, and a shape admits
    `founder 2026-99-99`, which is not a day he could have spoken on and which a
    shape check alone lets move the sealed `AGENTS.md`. `date.fromisoformat` is
    the whole
    cure. What this still does NOT do is decide whether he said it on that day —
    that is checked against his own word by a reader, and no program here can
    do it."""
    if not BASIS_FORMS.match(v):
        return False
    if v.startswith("unattended"):
        return True
    try:
        datetime.date.fromisoformat(v.split()[1])
    except (ValueError, IndexError):
        return False
    return True


def read_basis(parsed: list[tuple[str, str]]) -> tuple[str | None, list[str]]:
    """THE ONE READER. `(value, [])` when the trailer block declares exactly one
    well-formed basis; `(None, [reasons])` otherwise, each reason naming what is
    outside the form.

    Its callers: `sole_basis` for check 1, `check_trailers` for check 3, and
    `read_message` for `scripts/land.sh` §0a and for any other caller that needs
    the declaration of a message file. None of them matches the field itself.

    `packages/spine/tests/test_landing_control.py::ThereIsOneReader` holds the
    control's verdict equal to this function's over a table of message shapes,
    and fails if a caller is given a pattern of its own."""
    reasons = []
    keys = [k for k, _ in parsed]
    for t in sorted(t for t in SINGULAR_TRAILERS if keys.count(t) > 1):
        reasons.append("%s declared %d times — a landing declares ONE"
                       % (t, keys.count(t)))
    vs = basis_values(parsed)
    if not vs:
        reasons.append("no %s trailer — git parsed %d trailer(s): %s"
                       % (BASIS_TRAILER, len(parsed), ", ".join(keys) or "none"))
    elif BASIS_TRAILER not in [t for t in SINGULAR_TRAILERS if keys.count(t) > 1] \
            and not well_formed_basis(vs[0]):
        reasons.append("%s is %r — it must begin `founder <YYYY-MM-DD>` (his live "
                       "word, on a date that exists) or `unattended` (ruling 19 of "
                       "2026-09-13)" % (BASIS_TRAILER, vs[0][:80]))
    return (None, reasons) if reasons else (vs[0], [])


def sole_basis(c: dict) -> str | None:
    """The declared basis of commit `c`, or None. One line, so that check 1 and
    check 3 cannot drift apart: both are `read_basis` of the same parse."""
    return read_basis(c["trailers"])[0]


# ── 1 · no sealed path touched ───────────────────────────────────────────────

def check_sealed(paths: list[str], session, commits: list[dict]) -> tuple[bool, list[str]]:
    """The founder's hand only. His by seal (§2.1), and his in the stronger
    sense (§2.2) — the lanes a machine may name but never open.

    WHAT DECIDES A SEALED PATH IS THE DECLARATION, not the touch. Refusing ANY
    touch of a sealed path is wrong here: `6bcfb75` moved the sealed
    `AGENTS.md` under the founder's
    own ruling 2 of 2026-09-12 (*"This is his word for the edit to the sealed
    `AGENTS.md` and its mirror"*). A check that refuses a landing he ordered is
    not enforcing his seal, it is contradicting him.

    So the rule is ruling 13's own architecture, applied where it already
    belongs: a sealed path moves when the landing declares HIS word, dated, and
    never under `unattended`. That bounds ruling 19 of 2026-09-13's standing authority exactly
    where it should be bounded — an unattended hand may land corrections and
    mechanical fixes, and may never move a file he sealed. Seven of the twelve
    carry no content hash at all; for five of those the declaration is the only
    machine-checkable gate, and §2.1 of `exchange/THE_HANDOFF.md` names the two
    that carry another instrument beside the seal.

    THERE IS NO NOT-CHECKABLE DISPOSITION HERE, and no epoch exemption on this
    check: `test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_SEALED_CHECK` asserts a
    back-dated sealed touch is refused. A sealed touch is refused unless every
    commit in the range declares his dated word, or every commit in the range is
    named in `SEALED_BY_HIS_WORD` by full sha.
    """
    # A C-QUOTED PATH IS NOT A PATH, AND IT NEVER REACHES THE WALL AS ONE.
    # `run()` derives paths with `-z`, which never quotes, so this cannot fire
    # from the one caller there is. It exists because of what it guards: a
    # quoted name begins `"`, which sits exactly where `/sheets/` needs its
    # leading slash, so the lane test below would PASS a path into the
    # founder's own lanes. If a
    # future caller ever loses the `-z`, this refuses instead of waving it
    # through.
    quoted = sorted(p for p in paths if p.startswith('"'))
    if quoted:
        return False, ["• sealed set: ✗ REFUSED — %d path(s) arrived C-QUOTED, which "
                       "means a caller derived them without `-z`:" % len(quoted)]\
                      + ["  ✗ %s" % p for p in quoted]\
                      + ["  A quoted name matches nothing as a pathspec and defeats "
                         "the §2.2 lane test. Fix the derivation, never this check."]
    sealed = sorted(p for p in paths if p in set(session.SEALED))
    # SUBSTRING, AT ANY DEPTH, which is what the constants mean: `/sheets/`
    # matches `sheets/x.md` and `a/sheets/x.md` alike once the path is given a
    # leading slash, and `/crucible/ANSWERS` matches `crucible/ANSWERS_x.md`
    # because it is deliberately not slash-terminated.
    lanes = sorted(p for p in paths
                   if any(w in "/" + p for w in session.NEVER_OPEN)
                   or any(s in p for s in session.NEVER_OPEN_SUBSTR))
    if not sealed and not lanes:
        return True, ["• sealed set: ✓ none of the %d sealed paths touched, no "
                      "never-open lane touched" % len(session.SEALED)]
    out = []
    # A NEVER-OPEN LANE HAS NO LAWFUL MOTION BY A MACHINE, declared or not.
    # §2.2 is "do not even read", which no basis can license, so this half
    # refuses unconditionally.
    for p in lanes:
        out.append("  ✗ HIS LANE, NEVER OPENED (§2.2): %s" % p)
    if lanes:
        out.insert(0, "• sealed set: ✗ REFUSED")
        return False, out

    # NO EXEMPTION WINDOW HERE AT ALL. A window keyed on the author date, which
    # a committer writes, lets a sealed file be edited with no declaration by
    # setting one environment variable. The single historical landing that needs
    # accommodating is named by SHA instead, and a sha is not writable by a
    # pull request.
    if commits and all(c["sha"] in SEALED_BY_HIS_WORD for c in commits):
        for p in sealed:
            out.append("  · %s — sealed, touched by a landing already in history "
                       "under his own ruling (%s)"
                       % (p, ", ".join(sorted(c["sha"][:7] for c in commits))))
        out.insert(0, "• sealed set: ✓ %d sealed path(s) touched by a commit this "
                      "program names by sha" % len(sealed))
        return True, out

    # PER COMMIT, NEVER A POOLED LIST. A `bases` list holding only the values
    # that EXIST takes nothing from a commit carrying no declaration at all, so
    # a range of {declared-founder, undeclared} reads as "every commit declares"
    # — check 1's ✓ sentence prints while it is false of the range, and only
    # check 3's refusal of the undeclared commit reaches exit 1. That is a hole
    # closed by COMPOSITION and not by the check that reports on it, which is an
    # accident and not a design. Asked per commit, the sentence is true whenever
    # it is printed.
    #
    # AND ASKED OF THE ONE DECLARATION, NOT OF ANY LINE THAT LOOKS LIKE ONE.
    # A check scanning for any value beginning `founder `, wherever it sat,
    # while check 3 read the first, would let two `Landing-Basis:` trailers make
    # one commit founder-backed here and unattended there, and the sealed set
    # would move. `read_basis` is the closed form both read, so the sentence
    # below cannot be true of a different declaration than the one check 3
    # judges.
    his = [b if (b := sole_basis(c)) and b.startswith("founder ") else None
           for c in commits]
    if commits and all(his):
        out.append("  · declared under his word: %s" % "; ".join(sorted(set(his))[:3]))
        for p in sealed:
            out.append("  · %s — sealed, moving under that declaration (§2.1)" % p)
        out.insert(0, "• sealed set: ✓ %d sealed path(s) touched, every commit in "
                      "range declares the founder's own dated word" % len(sealed))
        return True, out

    for p in sealed:
        out.append("  ✗ SEALED, THE FOUNDER'S HAND ONLY (§2.1): %s" % p)
    out.insert(0, "• sealed set: ✗ REFUSED")
    out.append("  A sealed path moves only when the landing declares HIS word:")
    out.append("  `%s: founder <YYYY-MM-DD> …` on every commit in the range."
               % BASIS_TRAILER.title())
    out.append("  `unattended` is not a basis for a sealed path — ruling 19 of")
    out.append("  2026-09-13 grants corrections and mechanical fixes, not the seal.")
    out.append("  For the five §22 blocks he also re-pins evals/check_pins.py in")
    out.append("  the SAME ACT; editing a block without re-sealing is the fork")
    out.append("  that pin exists to refuse.")
    return False, out


# ── 2 · declared append-only files really are ────────────────────────────────

def check_append_only(base: str, head: str, declared: list[str],
                      tracked: frozenset) -> tuple[bool, list[str]]:
    """Zero deletions — which is exactly §4.7's *"zero deletions, every base
    line present in order"*: a diff that removes no line cannot have reordered
    or rewritten one either, because a rewrite is a deletion plus an add.

    AND THE DECLARED VALUES ARE VALIDATED HERE, INSIDE THE CHECK, NOT BEFORE IT.
    Validating them in `run()` costs this: a landing that edited the sealed
    `AGENTS.md` AND declared `:(nosuchmagic)x` is refused for the trailer and
    check 1's sealed finding is never printed — correct exit code, wrong
    report. A bad declaration is a
    DEFECT THIS CHECK FINDS, not a precondition that stops the program, so it
    becomes a refusal line here and every other check still runs and still says
    what it found."""
    bad, want, out, ok = [], [], [], True
    for path in sorted(set(declared)):
        try:
            pr_path(path, "the %s trailer" % APPEND_ONLY_TRAILER, tracked)
        except Refused as exc:
            ok = False
            bad.append(path)
            out.append("  ✗ %s" % exc)
    want = sorted((set(ALWAYS_APPEND_ONLY) | set(declared)) - set(bad))
    for path in want:
        stat = git("diff", "--no-renames", "--ignore-submodules=none", "--numstat", base, head, "--", path).strip()
        if not stat:
            out.append("  · %s untouched" % path)
            continue
        # EVERY ROW, NEVER THE FIRST. A pathspec can match more than one file,
        # and reading `stat.split("\t")[1]` reads row one and throws the rest
        # away: a declared `evidence` whose first row is `+1 -0` and whose second
        # is `-9` reports `+1 -0` and passes over the nine deleted lines.
        # `pr_path()`
        # refuses a declared value that is not a tracked FILE, which makes that
        # input unreachable through the trailer; this loop is why the function is
        # correct anyway, rather than correct because of a guard somewhere else.
        for row in stat.splitlines():
            added, removed = row.split("\t")[0], row.split("\t")[1]
            named = row.split("\t")[2] if len(row.split("\t")) > 2 else path
            if removed == "-":
                # `--numstat` prints `-\t-` for a BINARY path: git declines to
                # count lines, so "zero deletions" cannot be established either
                # way. Refuse — the safe direction — but say what actually
                # happened rather than printing "REMOVED - line(s)", which is
                # not a sentence.
                ok = False
                out.append("  ✗ %s is BINARY; git will not count its lines, so "
                           "append-only cannot be established. A path declared "
                           "append-only must be text." % named)
                continue
            if removed == "0":
                out.append("  · %s +%s -0" % (named, added))
                continue
            ok = False
            out.append("  ✗ %s REMOVED %s line(s) — it is append-only" % (named, removed))
    out.insert(0, "• append-only: %s %d path(s) checked; %d standing, %d declared "
                  "by this landing's %s trailer"
                  % ("✓" if ok else "✗ REFUSED", len(want), len(ALWAYS_APPEND_ONLY),
                     len(set(declared) - set(ALWAYS_APPEND_ONLY)), APPEND_ONLY_TRAILER))
    return ok, out


# ── 3 · the trailers present as git parses them ──────────────────────────────

def check_trailers(commits: list[dict]) -> tuple[bool, list[str]]:
    out, ok = [], []
    for c in commits:
        short = c["sha"][:7]
        if is_history(c["sha"]):
            out.append("  · %s is an ancestor of %s — already history, exempt"
                       % (short, BASIS_EPOCH_COMMIT[:7]))
            ok.append(True)
            continue
        parsed = c["trailers"]
        keys = [k for k, _ in parsed]
        bad = []
        # THE ONE READER, and its reasons verbatim. A check building its own
        # would be a second builder; two builders of one verdict is how they
        # drift.
        declared, why = read_basis(parsed)
        bad += why
        if not any(SESSION_TRAILER.match(k) for k in keys):
            bad.append("no <hand>-Session trailer (§4.9)")
        if ATTRIBUTION_TRAILER not in keys:
            bad.append("no %s trailer (§4.9)" % ATTRIBUTION_TRAILER)
        if bad:
            ok.append(False)
            out.append("  ✗ %s:" % short)
            out += ["      %s" % b for b in bad]
        else:
            ok.append(True)
            out.append("  · %s declares: %s" % (short, declared[:70]))
    good = all(ok)
    out.insert(0, "• trailers: %s %d commit(s), parsed by `git interpret-trailers "
                  "--parse`" % ("✓" if good else "✗ REFUSED", len(commits)))
    if not good:
        out.append("  A TRAILER IS A KEY IN THE COMMIT MESSAGE'S LAST PARAGRAPH.")
        out.append("  A blank line above a key puts it OUTSIDE the trailer block and")
        out.append("  git does not parse it. Keep the declaration, the session and")
        out.append("  the attribution CONTIGUOUS, with no blank line between them.")
    return good, out


# ── 4 · every digest a landed text claims matches the file it names ──────────

def check_digests(diff: str, head: str) -> tuple[bool, list[str]]:
    claims, out, ok = [], [], True
    for line in diff.splitlines():
        m = DIGEST_CLAIM.match(line)
        if m:
            claims.append((m.group(1), m.group(2)))
    # -z, for the reason at `run()`: `--name-only` C-quotes a path carrying a
    # non-ASCII byte, a quote, a backslash, a newline or a tab, and a quoted
    # name never matches the path it names.
    tracked = {p for p in git("ls-tree", "-r", "--name-only", "-z", head).split("\0") if p}
    checked = 0
    for want, path in claims:
        if path not in tracked:
            out.append("  · %s  %s — NOT CHECKABLE (no such path at head)"
                       % (want[:16], path))
            continue
        checked += 1
        blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (head, path)],
                              capture_output=True)
        if blob.returncode != 0:
            # DRIVEN, AND IT IS A SUBMODULE. `ls-tree -r` lists a gitlink
            # (mode 160000) as a leaf, so a path can be TRACKED at head and
            # still have no blob to read: `git show <head>:sub` is `fatal: bad
            # object`. Adding a submodule and then claiming a digest of it is
            # entirely within a pull request's power, so this refuses rather
            # than recording an inability.
            raise Refused("%s is tracked at %s but has NO READABLE BLOB there — a "
                          "submodule (gitlink) has none. A digest claim naming it "
                          "cannot be checked and this landing made the claim."
                          % (path, head[:12]))
        got = hashlib.sha256(blob.stdout).hexdigest()
        if got == want:
            out.append("  · %s  %s ✓" % (want[:16], path))
        else:
            ok = False
            out.append("  ✗ %s CLAIMS %s BUT IS %s" % (path, want, got))
    out.insert(0, "• digests: %s %d claim(s) added, %d checkable against the tree"
                  % ("✓" if ok else "✗ REFUSED", len(claims), checked))
    return ok, out


# ── 5 · the repository's own person-data guard, over the added lines ─────────

#: The repo-wide static scan's own exemption table, read from the file that
#: owns it rather than retyped. Each row is (path prefix, exact value): under
#: that prefix, that one value is not a finding. Read soft — if the file cannot
#: be read this returns no exemptions, which is STRICTER, never looser.
REGISTER_GUARD = "packages/spine/tests/test_fictional_register.py"

#: THE ONE FILE THAT REWRITES WHAT GIT SAYS ABOUT EVERY OTHER FILE. Not in
#: `SEALED` (measured — `.gitignore` is, this is not) and not tracked at base,
#: so check 1 has no reason to refuse a pull request that adds it.
#: `check_person_data` refuses a range that touches it; `--text` on the two
#: diffs is why that refusal is a lock and not the cure.
ATTRIBUTE_FILE = ".gitattributes"


def exemptions() -> tuple[list, str]:
    try:
        mod = load(REGISTER_GUARD, "_landing_register")
        rows = [(p, v.decode() if isinstance(v, bytes) else v)
                for p, v in getattr(mod, "_COMMIT_TRAILER", ())]
        return rows, "%d row(s) from %s" % (len(rows), REGISTER_GUARD)
    except Exception:                                         # noqa: BLE001
        return [], "NONE — %s unreadable; scanning without exemptions, which is stricter" % REGISTER_GUARD


def added_lines(base: str, head: str, path: str) -> list[str]:
    """The lines this range ADDS to `path` — asked of git, one path at a time.

    THE PATH COMES FROM GIT, NEVER FROM THE DIFF'S TEXT, and that is the whole
    point of doing it this way. Parsing one combined diff and taking each file's
    name from its `+++ b/<path>` header is defeated by this:
    an added line whose own CONTENT begins `++ b/<path>` renders as
    `+++ b/<path>` after the diff's own `+` is prefixed, and such a parser reads
    it as a header, attributing every following added line to a path of the
    attacker's choosing — `evidence/…`, which is exactly the prefix the one
    exemption below is scoped to.

    A checker whose purpose is to be trustworthy cannot be steered by the
    content it is reading. So the path is git's answer to a question about
    that path, and nothing inside the diff can change which file a line is
    attributed to.

    ponytail: one `git diff` per changed path rather than a parser. Splitting
    at the first `@@` drops the header block whole, so a `+++`-shaped line in
    the CONTENT is scanned as content — which is both safer and more correct
    than the special-case it replaces.
    """
    # `--text` IS LOAD-BEARING AND A PULL REQUEST IS WHY. Driven:
    # `.gitattributes` is NOT in `SEALED` and is NOT tracked at base, so check 1
    # has no reason to refuse a pull request that adds it, and two tokens —
    # `* -diff` — tell git that every file's diff has no text in it. Git then
    # prints `Binary files … differ` with NO hunk header.
    # `*.md binary` sets the same attribute for one extension. `--text` restores
    # the hunk for both shapes.
    #
    # THIS IS THE `-z` AND `--no-renames` FAMILY WITH ONE TURN ADDED. There, git
    # answers correctly and a parser can misread the answer. Here the PULL
    # REQUEST TELLS GIT WHAT TO ANSWER, which is why no amount of care in this
    # parser could close it.
    out = git("diff", "--no-renames", "--ignore-submodules=none", "--text", base, head, "--", path)
    _, sep, body = out.partition("\n@@")
    if not sep:
        # A diff this program cannot read is not an empty diff, and reporting a
        # file as contributing nothing when git declined to say what it
        # contributes is the exact shape of the defeat.
        if any(ln.startswith("Binary files ") for ln in out.splitlines()):
            raise Refused(
                "git will not show the text of %s — it printed `Binary files … "
                "differ` and no hunk, so this program cannot see what the "
                "landing added to it. A file the checker cannot read is not a "
                "file with nothing in it." % path)
        return []
    return [ln[1:] for ln in ("@@" + body).splitlines() if ln.startswith("+")]


def check_person_data(base: str, head: str, paths: list[str], pii,
                      exempt: list, note: str) -> tuple[bool, list[str]]:
    """THE REPOSITORY'S OWN GUARD, never a regex written here. `pii.py` is the
    single definition the repo-wide source scan and the runtime prompt guard
    both read; a second register in this file would be a second answer.

    AND THE REPOSITORY'S OWN EXEMPTION, for the same reason. The static scan in
    `packages/spine/tests/test_fictional_register.py` holds three exemption
    tables — `_SEALED_FOREIGN`, `_COMMIT_TRAILER` and `_VERBATIM_RECORD` — and
    this checker reads one of them, `_COMMIT_TRAILER`: one address under one
    prefix, the commit trailer quoted inside a door report under `evidence/`.
    Without that row this check refuses a door report that quotes the commit it
    judged. With any wider row it stops seeing a real address. So it is read
    from the file that owns it and applied per path.
    """
    # THE SECOND LOCK ON THE ATTRIBUTE DEFEAT. `--text` in `added_lines` and in
    # `run()`'s full diff is the cure; this clause is the lock beside it, so that
    # a landing which adds or changes the root `.gitattributes` is NAMED rather
    # than merely neutralised.
    #
    # WHY NOT `SEALED` INSTEAD. `SEALED` in
    # `tools/session.py` is the FOUNDER'S list — §2.1, his hand only — and
    # putting a file there asserts something about HIS authority that no ruling
    # of his covers. This is not his seal; it is a fact about what this checker
    # can read. A checker may say "a landing that rewrites what git tells me
    # about every other file in the range is a landing I refuse" entirely on its
    # own account, and it may not enlarge his seal on its own account. It is
    # also cheaper to lift: a future landing that genuinely needs
    # `.gitattributes` changes this clause, where changing `SEALED` would be a
    # claim about the seal.
    if ATTRIBUTE_FILE in paths:
        return False, [
            "• person-data: ✗ REFUSED — this landing adds or changes %s, which "
            "tells git what to say about EVERY file in this range." % ATTRIBUTE_FILE,
            "  Two tokens — `* -diff` — make git print `Binary files … "
            "differ` with no hunk header, so without `--text` this check reads",
            "  no added lines and check 4 reads no claim lines. `--text` on "
            "both diffs is the cure and is in place; this refusal is the",
            "  second lock, so the act is named and not merely",
            "  neutralised. It is the checker's own account and not the "
            "founder's seal: %s is NOT in `SEALED` and this does not put it"
            % ATTRIBUTE_FILE,
            "  there. A landing that genuinely needs it changes this clause — "
            "which is a checker change, and ruling 27 reserves that merge to him.",
        ]
    total, found, seen = 0, {}, 0
    for path in sorted(paths):
        lines = added_lines(base, head, path)
        if not lines:
            continue
        seen += 1
        total += len(lines)
        text = "\n".join(lines)
        for prefix, value in exempt:
            if path.startswith(prefix):
                # An exact hit only, as `_exempt_email` in the register applies it.
                exact = value.encode("utf-8")
                text = pii.EMAIL.sub(
                    lambda m: b"" if m.group(0) == exact else m.group(0),
                    text.encode("utf-8", "surrogatepass")).decode("utf-8", "surrogatepass")
        kinds = pii.non_fictional_pii(text)
        if kinds:
            found[path] = kinds
    if not found:
        return True, ["• person-data: ✓ clean over %d added line(s) in %d file(s) "
                      "(packages/spine/pii.py; exemptions: %s)"
                      % (total, seen, note)]
    # VALUE-FREE BY CONSTRUCTION: `non_fictional_pii` returns KINDS, never the
    # span. The PATH is named because a hand cannot cure what it cannot find.
    out = ["• person-data: ✗ REFUSED — the guard found person-data in %d file(s). "
           "THE VALUES ARE NOT PRINTED, here or anywhere." % len(found)]
    for path, kinds in sorted(found.items()):
        out.append("  ✗ %s: %s" % (path, ", ".join(kinds)))
    out.append("  Find them locally against packages/spine/pii.py; do not paste one")
    out.append("  into a report, a commit message, or a pull request body.")
    return False, out


# ── 6 · the T3 trail only grows, stays chained, and moves with its acts ──────

#: The T3 trail (3_Engineering.md:2248's interim log) and its verifier. Rulings
#: 68 and 82 left the vault copy without an agent writer; this file is the
#: trail's home from the landing that adds it to main.
TRAIL = "exchange/T3_TRAIL.md"
TRAIL_VERIFIER = "evals/t3_trail.py"

#: THE GOVERNED PATHS: a range touching one must add a trail row. The sealed
#: part is not listed here. It is the head's `session.SEALED` as Python
#: executes it (check 1's list), joined with the base's first plain
#: `SEALED = …` assignment as `sealed_at` reads it. Check 6 refuses a head
#: whose executed list and its own first plain assignment differ, so for a
#: base that itself passed this check as a head, the base's reading is the
#: list check 1 enforced there, within the ceiling `check_trail` states, and a
#: range cannot ungovern a path that list seals by deleting it in the same
#: range. A base that did not is read by its first plain assignment alone.
#: And a range
#: whose tools/session.py lists different SEALED paths at its two ends, as
#: `sealed_at` reads them (the first plain `SEALED = …` assignment), touches
#: the governed set by that change alone, so the landing that adds a path to
#: that list or removes one carries a row too.
GOVERNED_FILES = frozenset({"exchange/STANDING_AUTHORITY.md",
                            "exchange/PRESUMED_RULINGS.md",
                            "1_Vision.md", "3_Engineering.md"})

#: `exchange/RULINGS_<anything>.md` at the top of `exchange/` only. A regular
#: expression and not `fnmatch`, whose `*` crosses `/`.
RULINGS_FILE = re.compile(r"exchange/RULINGS_[^/]*\.md")


def blob_at(sha: str, path: str) -> bytes:
    """The bytes of `path` at `sha`, asked only for a path `ls-tree` lists there.

    A listed path with no blob is a submodule (gitlink), which a pull request
    can put in place of the trail; so a failure here is `Refused`, the same
    disposition `check_digests` gives a gitlink."""
    p = subprocess.run(["git", "-C", REPO, "cat-file", "blob", "%s:%s" % (sha, path)],
                       capture_output=True)
    if p.returncode != 0:
        raise Refused("%s is listed at %s but has NO READABLE BLOB there (a "
                      "submodule has none), so this checker cannot read it."
                      % (path, sha[:12]))
    return p.stdout


def sealed_at(sha: str, tree: frozenset) -> frozenset:
    """`SEALED` as `tools/session.py` spells it at `sha`, read with `ast` and
    never executed. Empty when that end has no `tools/session.py`.

    WHAT IS READ is the file's first top-level plain assignment to the name
    `SEALED` (`SEALED = …`). A later rebinding, an annotated assignment and
    an augmented one are not read, so Python's value of `SEALED` can differ
    from this reading; a file whose only binding is one of those has no
    `SEALED` this check can read. Check 6 refuses a head where Python's value
    and this reading list different paths (`check_trail`).

    WHAT IT GIVES. A literal list, tuple or set whose every member is a
    string gives those members (an empty one gives none). Every other
    reading is `Refused`, and the refusal names the kind it found: a literal
    of any other kind (a string, a dict, bytes, an integer, `None`, a float);
    a list, tuple or set holding a member that is not a string (a nested
    list, a number); a literal that cannot be built (`TypeError`, such as a
    set holding a list); a value that is not a literal (`ValueError`) or a
    file that does not parse (`SyntaxError`); and a file that binds no
    `SEALED` as above. So the kind of literal `SEALED` is bound to can never
    shrink what check 6 governs; what this reading leaves out is said above."""
    if "tools/session.py" not in tree:
        return frozenset()
    try:
        for node in ast.parse(blob_at(sha, "tools/session.py")).body:
            if isinstance(node, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "SEALED" for t in node.targets):
                value = ast.literal_eval(node.value)
                break
        else:
            raise Refused("tools/session.py at %s defines no SEALED this check "
                          "can read" % sha[:12])
    except (SyntaxError, ValueError, TypeError) as exc:
        raise Refused("tools/session.py at %s: SEALED could not be read as a "
                      "literal (%s)" % (sha[:12], type(exc).__name__))
    kind = type(value).__name__
    if isinstance(value, (list, tuple, set)):
        others = sorted({type(m).__name__ for m in value if not isinstance(m, str)})
        if not others:
            return frozenset(value)
        kind += " holding " + ", ".join(others)
    raise Refused("tools/session.py at %s: SEALED is a literal %s, not a list, "
                  "tuple or set of strings, so check 6 cannot read the sealed "
                  "set from it" % (sha[:12], kind))


def check_trail(base: str, head: str, paths: list[str], session,
                trees: dict) -> tuple[bool, list[str]]:
    """THE TRAIL AT THE BASE IS A BYTE-EXACT PREFIX OF THE TRAIL AT THE HEAD,
    THE CHAIN VERIFIES AT THE HEAD, AND A GOVERNED CHANGE ADDS A ROW.

    The prefix test is the whole of the append-only rule for this file, and it
    is stronger than check 2's zero deletions: a row inserted mid-file and an
    edit of the last row (which breaks no chain link) both fail it. So the
    trail is not in `ALWAYS_APPEND_ONLY`; one refusal per defect is enough.

    WHICH PATHS ARE SEALED IS ITSELF GOVERNED. First, on every range whatever
    its paths, the head's `SEALED` as Python executes it (the list check 1
    enforces) must list the same paths as the head's first plain
    `SEALED = …` assignment, which `sealed_at` reads without executing the
    file; if they differ, check 6 refuses before it reads the trail or loads
    its verifier, with a row or without one. So a later binding, an augmented assignment, a call
    that changes the list or a data file the module reads, whenever it makes
    the paths differ, is refused. The sealed
    part of the governed set is then that executed list joined with the
    base's first plain assignment. When the range touches tools/session.py,
    the first plain assignments at its two ends are compared too: if they
    list different paths, the range touches the governed set, listed as
    tools/session.py with the count of paths removed and added, so adding a
    path to that list and removing one each need a row. For a base that
    itself passed this check as a head, its first plain assignment is the
    list check 1 enforced on the run that passed it, within the ceiling below,
    so a range cannot ungovern a path that list seals by deleting it in the
    same range. A base that did not is still read by its first plain
    assignment alone, and a path it sealed other than through that assignment
    is not governed by it.

    WHO CAN CAUSE EACH REFUSAL. Every one below is the pull request's: it
    deletes or rewrites the trail, breaks the chain, writes bytes the verifier
    rejects, deletes `evals/t3_trail.py` or makes its loading raise an
    `Exception` (`load()` refuses), edits tools/session.py so that its
    `SEALED` is not a literal list, tuple or set of strings (`sealed_at`
    refuses), makes the head's executed `SEALED` and its first plain
    assignment list different paths (through tools/session.py or a file it
    reads; one whose executed list depends on the run's environment is
    refused on every run where the two differ, and passes this comparison on
    a run where they agree), leaves in `SEALED` an object whose iteration
    raises an `Exception` here, or touches a governed path,
    or changes which paths `SEALED`'s first plain assignment lists, with no
    row. Or its head's tree lists one path twice, which `run()` refuses where
    it builds `trees`, before this check runs.
    None is a could-not-judge, so each exits 1; the ceiling below names the
    routes measured by which a pull request can end this program with exit 0
    instead, and that is not a closed list. A base whose tree lists a path
    twice meets the same refusal, by a line naming the base. That line does
    not say who wrote that tree: this program does not judge a range against
    it, and a human looks. Under a UTF-8
    locale, bytes that are not UTF-8 never reach this check: `run()` reads
    the range's diff through `git()`, whose decode raises before any check
    runs, and `main()`'s catch-all refuses with exit 1 and no check line
    printed.

    A BASE WITH NO TRAIL (the range that creates it) has nothing to protect:
    the head's chain must verify, and a governed path touched in that range
    still needs at least one row.

    THE CEILING, DISCLOSED: this proves a row was ADDED, not that the row
    describes the change; the doors and the records door judge that. And like
    every check here, check 6 executes whatever check_landing.py and
    t3_trail.py the branch under test carries: `.github/workflows/door.yml`
    names that shape for check_landing.py, and t3_trail.py extends it. One
    case of it is not a refusal at all. A verifier whose module-level code
    raises `SystemExit(0)` or calls `os._exit(0)` ends this program inside
    `load()`, with exit 0 and no check line printed, because `load()` catches
    `Exception` only. `load()` runs tools/session.py and packages/spine/pii.py
    the same way, before any check. A second route lies in verifier code
    that runs later: `raise SystemExit(0)` or `os._exit(0)` as the first
    statement of `verify()` ends this program when check 6 calls `verify()`,
    again with exit 0 and no check line printed. `SystemExit` passes this
    function's `except Exception`, `run()` and `main()`; `os._exit(0)` ends
    the process at once without flushing, so with the output on a pipe or in
    a file not even the range's header line appears, while under `-u` or on a
    terminal that one line does. A third route lies in what tools/session.py
    leaves in `SEALED`, whose iteration runs when a check reads it: raising
    `SystemExit(0)` there, in check 6 as measured, ends this program the same
    way. Any code a loaded module runs in this process, at load or when a
    check calls it, can end it the same way too, or can raise `CannotRun`,
    which turns the run into a could-not-judge with exit 0. An object can also
    answer each reader differently, so that check 1 sees other paths than this
    comparison does; that is this ceiling too. And a head whose objects git
    cannot read is a could-not-judge with exit 0 as well: a tree deeper than
    `core.maxTreeDepth`, a corrupt tree, a tree naming a missing blob and a
    corrupt commit at the head each did that on the local git, run from the
    base's tree, because `git checkout` of each such head failed first. The
    last of them reaches `run()`'s first test, whose message says no pull
    request can cause that, which stands only as far as no such head can
    arrive. Whether GitHub's receive and actions/checkout let one reach this program is not
    measured. A tree git's own fsck refuses either fails a local checkout,
    which on CI would stop the job at its checkout step (by reading door.yml;
    no run measured it), or checks out. Of those that check out, what this
    program enforces is that the tree at neither end of a range lists a path
    twice, so `<sha>:<path>` and a checkout cannot be handed different entries
    of one listed name. It enforces no more of readers than that: on the local
    git a name listed once still read differently where a second name differed
    only by case, on a case-insensitive checkout, and where an attributes file
    below the root changed what a fresh checkout wrote. Whether GitHub's
    receive takes a tree fsck refuses is not measured."""
    try:
        executed = frozenset(session.SEALED)
        sealed = frozenset(session.SEALED) | sealed_at(base, trees[base])
    except Refused:
        raise
    except Exception as exc:                                  # noqa: BLE001
        return False, ["• T3 trail: ✗ REFUSED — tools/session.py at %s: SEALED as "
                       "Python executes it could not be read as a set of paths "
                       "(%s), so it cannot be compared with its first plain "
                       "`SEALED = …` assignment" % (head[:12], type(exc).__name__)]
    written = sealed_at(head, trees[head])
    if executed != written:
        return False, ["• T3 trail: ✗ REFUSED — tools/session.py at %s: SEALED as "
                       "Python executes it and its first plain `SEALED = …` "
                       "assignment list different paths (%d only in the executed "
                       "list, %d only in the assignment). Check 1 enforces the "
                       "executed list, and a later range reads this head as its "
                       "base by the first plain assignment, so the two must agree: "
                       "change SEALED only through that assignment"
                       % (head[:12], len(executed - written), len(written - executed))]
    touched = sorted(p for p in paths if p in sealed or p in GOVERNED_FILES
                     or RULINGS_FILE.fullmatch(p))
    # ponytail: the base is read by its first plain assignment alone. That is
    # check 1's list there wherever the two agree, as they did on any run where
    # that base passed the comparison above as a head; a base older than this
    # check that sealed a path other than through that assignment does not
    # govern that path here. The comparison sees only the paths `SEALED` yields
    # when iterated, not an object that answers each reader differently, which
    # is the ceiling below. Upgrade, if such a base is ever judged again:
    # execute the base's tools/session.py from its blob in a subprocess and
    # join that list too.
    if "tools/session.py" in paths:
        was, now = sealed_at(base, trees[base]), sealed_at(head, trees[head])
        if was != now:
            touched.append("tools/session.py (SEALED: %d removed, %d added)"
                           % (len(was - now), len(now - was)))
    at_base, at_head = TRAIL in trees[base], TRAIL in trees[head]
    if not (touched or at_base or at_head):
        return True, ["• T3 trail: ✓ no governed path touched, and %s exists at "
                      "neither end, so there is nothing to hold" % TRAIL]
    listed = ["  · governed, touched: %s" % p for p in touched]
    if at_base and not at_head:
        return False, ["• T3 trail: ✗ REFUSED — %s exists at base and this range "
                       "DELETES it; the trail only grows" % TRAIL] + listed
    if not at_head:
        return False, ["• T3 trail: ✗ REFUSED — %d governed path(s) touched and "
                       "there is no %s at head to carry the row"
                       % (len(touched), TRAIL)] + listed
    verifier = load(TRAIL_VERIFIER, "_landing_t3_trail")
    old = blob_at(base, TRAIL) if at_base else b""
    new = blob_at(head, TRAIL)
    if not new.startswith(old):
        return False, ["• T3 trail: ✗ REFUSED — %s at base (%d bytes) is not a "
                       "byte-exact prefix of it at head (%d bytes): a row or the "
                       "header that exists at base was changed, dropped, moved or "
                       "had something inserted before it" % (TRAIL, len(old), len(new))
                       ] + listed
    counts = []
    for end, data in (("head", new), ("base", old)):
        try:
            counts.append(verifier.verify(data) if data else 0)
        except Exception as exc:                              # noqa: BLE001
            return False, ["• T3 trail: ✗ REFUSED — the chain does not verify at "
                           "%s: %s: %s" % (end, type(exc).__name__, exc)] + listed
    at_h, at_b = counts
    if touched and not at_h > at_b:
        return False, ["• T3 trail: ✗ REFUSED — %d governed path(s) touched, and "
                       "the trail holds %d row(s) at base and %d at head: a "
                       "governed change brings its trail row in the same range"
                       % (len(touched), at_b, at_h)] + \
                      ["  ✗ governed, touched: %s" % p for p in touched]
    return True, ["• T3 trail: ✓ chain verifies over %d row(s) at head (%d at "
                  "base, its bytes kept as a prefix); %d governed path(s) touched"
                  % (at_h, at_b, len(touched))] + listed


def read_commits(base: str, head: str) -> list[dict]:
    """Every commit in the range, with its trailers, read ONCE.
    Three of the six checks ask about the same messages."""
    out = []
    for sha in git("rev-list", "%s..%s" % (base, head)).splitlines():
        if not sha:
            continue
        out.append({
            "sha": sha,
            "trailers": trailers(sha),
        })
    return out


def run(base: str, head: str) -> int:
    # FIRST: IS THE SUBJECT HERE AT ALL? A sha this checkout does not carry is
    # the environment's answer and not the pull request's — a shallow clone, a
    # `fetch-depth` too small, a fetch that half-finished. Nothing in a diff can
    # remove a commit from the checkout it is being compared in. So this is
    # could-not-judge: recorded, exit 0. It is asked BEFORE reachability because
    # `is_ancestor` answers False for this and for the defeat below alike.
    for label, sha in (("base", base), ("head", head)):
        if not is_commit(sha):
            raise CannotRun(
                "%s %s is not a commit this checkout carries, so there is nothing "
                "here to read. A shallow clone or a short `fetch-depth` does this; "
                "no pull request can." % (label, sha[:12]))
    # THEN: DOES THE RANGE EXIST? Both shas are here, so what follows is a fact
    # about the pull request's OWN graph and this checker is judging it. This
    # guard refuses a reversed range (`--base <newer> --head <older>`) and
    # closes a `git replace --graft` defeat, which works by making head
    # unreachable from base. Neither is an inability: the checker read the graph
    # and refused what it found.
    if not is_ancestor(base, head):
        raise Refused(
            "git did not confirm base %s as an ancestor of head %s. Both shas "
            "are in this checkout, so this is the range as given."
            % (base[:12], head[:12]))
    if not git("rev-list", "%s..%s" % (base, head)).strip():
        raise Refused(
            "the range %s..%s is EMPTY. A checker that reports six clean "
            "checks over no commits is asserting nothing." % (base[:12], head[:12]))
    session = load("tools/session.py", "_landing_session")
    pii = load("packages/spine/pii.py", "_landing_pii")
    # -z IS LOAD-BEARING, AND EVERY CHECK BELOW DEPENDS ON IT. Without it git
    # C-QUOTES any path carrying a non-ASCII byte, a quote, a backslash, a
    # newline or a tab (`core.quotePath` defaults true) — `exchange/naïve.md`
    # arrives as `"exchange/na\303\257ve.md"`, quotes and all. The quoted
    # string matches NOTHING when fed back as a
    # pathspec, so `added_lines` finds no lines for it; and in
    # `check_sealed` the leading `"` sits exactly where `/sheets/` needs its
    # slash, so `"sheets/…"` and `"exchange/founder-lane/…"` do not meet the
    # §2.2 lane wall.
    #
    # `-z` never quotes. EVERY `--name-only` derivation in this file carries it
    # — the lane wall's, the person-data scan's and the digest lookup's alike —
    # and `test_EVERY_path_derivation_carries_minus_z` asserts that of the file
    # rather than of a count.
    # `--no-renames` IS LOAD-BEARING TOO, AND IT IS THE SAME LINE. Rename
    # detection is ON by default, so a MOVED file is reported under its NEW name
    # only. Without the flag a `git mv` of a sealed path is reported under its
    # new name alone, so check 1 does not see the sealed name among `paths` —
    # an AFFIRMATIVE CLEARANCE for the exact act check 1 refuses. (A pure
    # `git rm` is refused either way; without the flag, deletion is caught and
    # moving is not.) With the
    # flag, git reports the old path as a deletion and the new one as an
    # addition, so the sealed name is in `paths` and check 1 refuses.
    #
    # Every other `git diff` in this file carries it too, so the whole program
    # reads ONE SHAPE OF HISTORY. A pathspec on the new name stops git pairing
    # it with the old, so `git diff -- <newname>` on a pure rename OVER-reports
    # rather than under-reports it — on this repository's own `Dockerfile` (123
    # lines), a `git mv` then
    # `git diff --numstat HEAD~1 HEAD -- moved_Dockerfile` returns `123  0`,
    # the whole file counted as added, against an `R100` in `--name-status`. And
    # with the flag stripped from every site that carries it, rename+person-data,
    # rename+digest-claim and a pure rename of a file already holding
    # person-data all still exit 1.
    #
    # NO COUNT HERE, DELIBERATELY — the sentence above is directional, not
    # numeric.
    # The counterexamples, derived with `--numstat` per the rule below: an empty
    # file returns `0  0`, and a BINARY file returns `-  -` — git declines to
    # count lines for it at all — both `R100` in `--name-status`. That `-` is
    # the cleaner demonstration: a pathspec on the new name is not a
    # line-counting instrument, and git says so itself rather than answering
    # zero.
    #
    # `--ignore-submodules=none` IS ON EVERY `git diff` HERE TOO, AND THE PULL
    # REQUEST TELLS GIT WHAT TO READ. Without it, on a range holding a gitlink, a
    # plain `git diff` reads the working tree's `.gitmodules`, the pull request's
    # own file: bytes that are not valid config make the diff fail, and
    # `ignore = all` in a valid file leaves a gitlink out of `paths`. With the
    # flag git does not consult that file.
    #
    # NO NUMBER IN THIS PROGRAM'S OWN DOCUMENTATION MAY BE DERIVED BY GREPPING
    # DIFF TEXT. `… | grep -c '^+'` over that `Dockerfile`'s diff returns 124
    # where the content is 123 lines, because the `+++ b/…` header counts as
    # content — the mirror image of a forged `++ b/…` CONTENT line consumed as a
    # HEADER. The diff text is the thing this program refuses to trust, so it
    # is the thing this program must not measure with. The instruments are
    # `--numstat`,
    # `--name-status` and `ls-tree`: git's own answers, needing no parsing.
    paths = [p for p in git("diff", "--no-renames", "--ignore-submodules=none", "--name-only", "-z",
                            base, head).split("\0") if p]
    commits = read_commits(base, head)
    # `--text` for the same reason as `added_lines`: `DIGEST_CLAIM` matches `+`
    # lines of THIS text.
    # NOT added to `check_append_only`'s `--numstat`: that check's `-\t-` branch
    # is a deliberate safe refusal for a binary path declared append-only.
    diff = git("diff", "--no-renames", "--ignore-submodules=none", "--text", base, head)

    # ONE TREE LISTING ONE PATH TWICE IS REFUSED HERE, AT EITHER END, BEFORE ANY
    # CHECK RUNS. On the local git `<sha>:<path>` read the first entry of such a
    # name and a checkout wrote the second, so a check that reads the first
    # judges bytes a reader of the second never sees. `-t` lists trees too, so a
    # file and a directory under one name meet the same test. This listing is
    # for this test alone: `trees` below keeps its own, so no check's membership
    # test moves. Of a base it says only what the tree lists, not who wrote it,
    # and a cause this program cannot name it cannot certify as environmental.
    for label, end in (("base", base), ("head", head)):
        seen = set()
        for p in git("ls-tree", "-r", "-t", "--name-only", "-z", end).split("\0")[:-1]:
            if p in seen:
                raise Refused(
                    "the tree at %s %s lists %r more than once, so `<sha>:<path>` "
                    "and a checkout can read different entries of that one name. "
                    "No check ran." % (label, end[:12], p[:80]))
            seen.add(p)

    # THE TREE AT BOTH ENDS, SO A PATH THIS LANDING ADDS AND A PATH IT DELETES
    # BOTH RESOLVE. `pr_path()` below is membership in this set; everything the
    # pull request writes that becomes a git argument is checked against it.
    # Kept per end as well, because check 6 asks which end holds the trail.
    trees = {end: frozenset(
        p for p in git("ls-tree", "-r", "--name-only", "-z", end).split("\0") if p)
        for end in (base, head)}
    tracked = trees[base] | trees[head]

    # NOT VALIDATED HERE — `check_append_only` does it, so a bad declaration is
    # a refusal line beside check 1's finding rather than an exception that
    # replaces it.
    declared = [p.strip() for c in commits for k, v in c["trailers"]
                if k == APPEND_ONLY_TRAILER for p in v.split(",") if p.strip()]
    # A TAUTOLOGY TODAY, AND THAT IS THE POINT. These came from git's own
    # `--name-only -z`, so every one is already relative, `..`-free and in
    # `tracked`. It fires only if a derivation above ever stops being git's
    # answer — the same reason `check_sealed` still refuses a C-quoted path its
    # one caller cannot produce. `added_lines` hands each of these straight back
    # to git as a pathspec.
    for p in paths:
        pr_path(p, "the diff's own path list", tracked)

    print("check_landing: base %s  head %s  %d commit(s)  %d path(s)"
          % (base[:12], head[:12], len(commits), len(paths)))
    # RUN THEM ONE AT A TIME, BECAUSE A REFUSAL ALREADY COMPUTED MAY NEVER BE
    # ERASED BY A LATER INABILITY. Ruling 28 of 2026-09-13 says a checker that
    # DOES judge and refuses always blocks; a checker that later discovers it
    # cannot judge something ELSE has not unjudged what it judged.
    checks = (
        lambda: check_sealed(paths, session, commits),
        lambda: check_append_only(base, head, declared, tracked),
        lambda: check_trailers(commits),
        lambda: check_digests(diff, head),
        lambda: check_person_data(base, head, paths, pii, *exemptions()),
        lambda: check_trail(base, head, paths, session, trees),
    )
    results, stopped = [], None
    for fn in checks:
        try:
            results.append(fn())
        except (CannotRun, Refused) as exc:
            stopped = exc
            break
    for ok, lines in results:
        for line in lines:
            print(line)
    refused = [i for i, (ok, _) in enumerate(results, 1) if not ok]
    if stopped is not None and refused:
        print("\ncheck_landing: ✗ REFUSED — check(s) %s"
              % ", ".join(str(i) for i in refused))
        print("  check %d then stopped this run: %s" % (len(results) + 1, stopped))
        print("  A REFUSAL ALREADY COMPUTED SURVIVES ANY LATER INABILITY. The")
        print("  refusal above was reached before that, and stands on its own.")
        return 1
    if stopped is not None:
        raise stopped
    if refused:
        print("\ncheck_landing: ✗ REFUSED — check(s) %s"
              % ", ".join(str(i) for i in refused))
        return 1
    print("\ncheck_landing: ✓ all six checks clean")
    return 0


#: Stderr's whole first line when `--message` refuses a message. `scripts/land.sh`
#: accepts exit 1 as a refusal only when this is stderr's whole first line, so a
#: crash that also exits 1 cannot be read as one. Defined here; a witness holds
#: the control's copy equal to it.
MESSAGE_REFUSAL_MARKER = "check_landing --message: REFUSED"

#: `--message` exit status when this program could not read the message at all.
#: Any status but 0 and 1 means the same thing to a caller; this is the one it
#: uses for an inability it can name itself.
MESSAGE_CANNOT_RUN = 3


def read_message(path: str) -> int:
    """`--message FILE`: the declaration reader, on a message that is not a
    commit yet.

    Exit 0 prints the sole declared basis as one line on stdout and writes
    nothing to stderr. Exit 1 writes `MESSAGE_REFUSAL_MARKER` as the first bytes
    of stderr and nothing to stdout. Exit `MESSAGE_CANNOT_RUN` writes a named
    line to stderr without the marker.
    """
    try:
        # BYTES, handed to git undecoded. A message file carrying a byte that is
        # not valid UTF-8 raises `UnicodeEncodeError` inside
        # `subprocess.run(..., text=True)` when the string came from
        # `errors="surrogateescape"`.
        body = open(path, "rb").read()
    except OSError as exc:
        print("check_landing --message: cannot read %s: %s" % (path, exc),
              file=sys.stderr)
        return MESSAGE_CANNOT_RUN
    try:
        # `-C REPO` on this call as on every other in this program: `trailer.*`
        # configuration is read from the repository, not from the caller's
        # working directory.
        p = subprocess.run(["git", "-C", REPO, "interpret-trailers", "--parse"],
                           input=body, capture_output=True)
        parsed = p.stdout.decode("utf-8", "replace")
    except Exception as exc:                                  # noqa: BLE001
        print("check_landing --message: this program raised %s: %s"
              % (type(exc).__name__, exc), file=sys.stderr)
        return MESSAGE_CANNOT_RUN
    if p.returncode != 0:
        print("check_landing --message: `git interpret-trailers --parse` exited "
              "%d on %s" % (p.returncode, path), file=sys.stderr)
        return MESSAGE_CANNOT_RUN
    try:
        declared, why = read_basis(normalise(parsed))
    except Exception as exc:                                  # noqa: BLE001
        print("check_landing --message: this program raised %s: %s"
              % (type(exc).__name__, exc), file=sys.stderr)
        return MESSAGE_CANNOT_RUN
    if declared is None:
        print(MESSAGE_REFUSAL_MARKER, file=sys.stderr)
        print("  this message declares no basis this campaign can read.",
              file=sys.stderr)
        for w in why:
            print("  ✗ %s" % w, file=sys.stderr)
        print("  `git interpret-trailers --parse` returned:", file=sys.stderr)
        for line in (parsed.splitlines() or ["(nothing — no trailer block)"]):
            print("      %s" % line, file=sys.stderr)
        return 1
    print(declared)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="check_landing.py",
                                description=__doc__.split("\n")[0])
    p.add_argument("--base", help="the sha the landing was scoped against")
    p.add_argument("--head", help="the head sha of the pull request")
    p.add_argument("--message", metavar="FILE",
                   help="read THE declared basis out of a commit message file and "
                        "print it; the one reader `scripts/land.sh` calls, so no "
                        "caller carries a pattern of its own")
    args = p.parse_args(argv)
    if args.message is not None:
        if args.base or args.head:
            p.error("--message reads a message file; it takes no --base/--head")
        try:
            return read_message(args.message)
        except Exception as exc:                              # noqa: BLE001
            # The same catch-all the commit path has below, so no caller is ever
            # handed a traceback where it expects a verdict.
            print("check_landing --message: this program raised %s: %s"
                  % (type(exc).__name__, exc), file=sys.stderr)
            return MESSAGE_CANNOT_RUN
    if not (args.base and args.head):
        p.error("--base and --head are both required (or use --message FILE)")
    try:
        return run(args.base, args.head)
    except Refused as exc:
        print("\ncheck_landing: ✗ REFUSED — %s" % exc)
        print("  This is a JUDGEMENT, not an inability.")
        print("  Ruling 28 of 2026-09-13 — a")
        print("  checker that judges and refuses always blocks, with no override")
        print("  below the founder. Not every refusal says which end holds what it "
              "names. What only the tree at the base holds is not the branch's to "
              "cure, and a human looks. What the pull request can change, cure it in "
              "the pull request.")
        return 1
    except CannotRun as exc:
        # RECORDED WHERE A GREEN CHECK IS READ, not only where a red one is.
        # Ruling 28 turns this exit green. Under Actions this is also printed as
        # a `::warning` line. Written only under Actions, because the token is
        # noise in a hand's terminal and the next two lines say the same thing
        # there.
        if os.environ.get("GITHUB_ACTIONS"):
            print("::warning title=check_landing COULD NOT JUDGE::%s" % exc)
        print("\ncheck_landing: ⚠ COULD NOT JUDGE — %s" % exc)
        print("  This checker takes this for the environment's doing; code a pull request's own modules run can raise it too (check 6's ceiling). Ruling")
        print("  28 of 2026-09-13 — a checker that CANNOT judge is recorded and")
        print("  does not block. THIS IS NOT AN APPROVAL and may never be written")
        print("  as one: not all six checks ran. What clears the landing is")
        print("  the oracle green and two checkers that built none of it signing.")
        return 0
    except Exception as exc:                                  # noqa: BLE001
        print("\ncheck_landing: ✗ REFUSED — the checker itself raised %s: %s"
              % (type(exc).__name__, exc))
        print("  UNEXPECTED means the cause is UNKNOWN, and a cause this program")
        print("  cannot name is one it cannot certify as environmental — so this")
        print("  refuses rather than recording an inability. Two added bytes of")
        print("  invalid UTF-8 in any file reach here through `text=True`.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
