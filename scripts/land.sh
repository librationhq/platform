#!/usr/bin/env bash
#
# scripts/land.sh — THE LANDING CONTROL (MX-06).
#
# ─────────────────────────────────────────────────────────────────────────────
# WHY THIS FILE EXISTS, in the hand's own confession (commit d672168,
# 2026-08-14, "repairing my own false green"):
#
#   "the staging filter I wrote for the landing chain kept fix_plan.md among
#    the markdown files and silently dropped ARCHITECTURE.md and the console's
#    DESIGN.md with it."
#
#   "the gated chain runs the suite against the WORKING TREE and then stages a
#    list. When the list is narrower than the tree, the thing verified and the
#    thing committed are two different states, and every green after that is a
#    statement about bytes nobody committed. A fresh clone of the last two tips
#    would have failed the drift guard on the first run."
#
# Two commits (fb17530, cbbaec5) shipped green with drift-guarded canon
# missing. The guard that would have caught them in a fresh clone is
# test_assignment_words.py::test_canons_authoritative_table_carries_every_
# sealed_literal, which holds ARCHITECTURE.md §5.7's closed literal table
# SET-EQUAL to `spine.event_literals` — the table migration 0102 populates.
#
# ─────────────────────────────────────────────────────────────────────────────
# WHAT "THE ORACLE VERDICT BOUND TO THE EXACT COMMITTED TREE" MEANS
# MECHANICALLY, because it is a claim about two different objects:
#
#   • a commit records the INDEX (`git write-tree`).
#   • the oracle reads the WORKING TREE (files on disk).
#
# So the binding is the one assertion that makes those two the same bytes:
#
#     AFTER STAGING, EVERY PATH WHOSE WORKING TREE DIFFERS FROM THE INDEX
#     MUST BE A PATH THE OPERATOR DECLARED BY NAME IN FOUNDER_HELD.
#
# With FOUNDER_HELD empty that reads: the bytes the oracle verified ARE the
# bytes the commit records. With it non-empty it reads: they are the same
# except on paths named out loud, in this run's own transcript, BEFORE any
# verification ran. There is no third case.
#
# THE EXCLUSION MECHANISM IS EXACTLY ONE, AND IT IS A LIST OF NAMES.
# FOUNDER_HELD — the sheets awaiting the founder's marks. Never a pattern,
# never a glob, never "the markdown files". A pattern is what failed on
# 2026-08-14; §3 below refuses one structurally, because a pattern cannot
# appear in the residue set and therefore can never satisfy the equality.
#
# THE ORDER IS THE LAW. READ THE DECLARED BASIS → derive → stage → BIND →
# NAME THE BRANCH → verify → BIND again → commit → push → open the pull
# request → STOP.
# THE BASIS IS READ FIRST, BEFORE A SINGLE PATH IS STAGED, and that position is
# not cosmetic: a refusal after §2 would leave the whole staging set IN THE
# INDEX — a refusal that mutates the tree it refuses. Here it leaves the
# index exactly as it found it.
# The first binding runs BEFORE verification, so a run whose staging is
# narrower than its tree spends zero seconds pretending to prove something.
# The branch is NAMED there too, and every refusal it can earn is spent in the
# same zero seconds — a landing that cannot end must not run a gate.
# And the binding is a POST-CONDITION ON THE INDEX, not a restatement of the
# derivation: it holds no matter how staging was narrowed — by a hand list, a
# bad parse, a decoy, a concurrent writer. That independence is the office's
# actual demand and is what the witness in
# packages/spine/tests/test_landing_control.py drives, by planting the
# 2026-08-14 hand-filter as a lying `git` on PATH.
#
# WHAT THIS CONTROL DOES NOT BIND — named here, because an unstated ceiling
# is how the last false green got its cover:
#
#   • THE HELD PATHS ARE ON DISK WHILE THE ORACLE RUNS. FOUNDER_HELD subtracts
#     from the COMMIT, not from the verification: the gate reads a tree that
#     still carries the founder's unmarked sheets, and the commit lands
#     without them. That is a genuinely smaller claim than "verified ≡
#     committed", and it is the price of holding anything at all. What makes
#     it survivable is that it is DECLARED — every held path is printed by
#     name, in this run's own transcript, before verification starts — which
#     is the entire distance from 2026-08-14, where the dropped paths were
#     named nowhere. A run with an EMPTY FOUNDER_HELD has no gap at all, and
#     that is the normal case.
#
#   • IGNORED FILES ARE INVISIBLE HERE. `git status --porcelain` does not list
#     them, so the binding cannot see them: they are part of the world the
#     oracle read and no part of the commit. That is what .gitignore MEANS —
#     the same kind of named exclusion FOUNDER_HELD is, only permanent and
#     already reviewed.
#
#   • A HAND WITH A SHELL CAN STILL LIE. LAND_VERIFY, a mutated copy of this
#     file, a `git commit` typed directly — none of that is closed by a
#     script, and this file does not pretend otherwise. What it closes is the
#     ACCIDENT, which is what actually happened on 2026-08-14: a filter
#     written in good faith, doing exactly what it was told, dropping two
#     files nobody looked for.
#
# ─────────────────────────────────────────────────────────────────────────────
# THE ENDING IS A PULL REQUEST, AND THIS CONTROL DOES NOT MERGE IT.
#
# 2026-08-19 the founder seated branch protection on `main` — required status
# check `success-condition (the oracle)`, `strict: true`, `enforce_admins:
# true`, force-pushes off — and on its first real test it refused the
# accountable hand's own push:
#
#     ! [remote rejected] main -> main (protected branch hook declined)
#
# So the old ending — `git push` onto `main` — is not flagged off here, it is
# GONE. A script with a working push-to-main is a script somebody will use on
# the day the protection is lifted for five minutes.
#
# WHY IT HANDS BACK AND STOPS instead of waiting for CI and merging. Measured
# against this repo on 2026-08-19, verbatim:
#
#     $ gh pr merge <n> --auto --squash
#     GraphQL: Auto merge is not allowed for this repository
#              (enablePullRequestAutoMerge)
#
#   GitHub's OWN auto-merge — the server-side kind, where no process is left
#   holding a merge key — is off at the repository level (`autoMergeAllowed:
#   false`, agreed by the REST and GraphQL APIs). Turning it on is a
#   repository setting that would apply to every pull request forever, and it
#   is the founder's switch, not this script's to flip on its way past.
#
#   That leaves exactly one way to make this control end-to-end: poll CI until
#   it finishes, then call
#   `gh pr merge`. That is an unattended shell process holding the merge key
#   to the branch the founder protected THIS MORNING to keep unattended hands
#   off it. The protection carries NO required review, so nothing whatsoever
#   would stand between a green check and `main` except this file's own
#   judgment — which is the arrangement that was just taken away.
#
#   And CI is a SECOND WITNESS OF THE SAME ORACLE the gate above already ran.
#   It adds a machine, not a mind. The only thing a human return adds is the
#   human, and that is the entire content of the control. So the run ends
#   with a url and the command, and a named person types it.
#
#   What is handed back cannot merge a red pull request. Measured, on the
#   probe PR opened for exactly this question:
#
#     $ gh pr merge <n> --squash        # required check still pending
#     X Pull request librationhq/platform#2 is not mergeable: the base branch
#       policy prohibits the merge.
#
#   (`--admin` is that message's third suggestion. It appears nowhere in this
#   file and belongs nowhere in a successor.)
#
# `strict: true` MEANS A BRANCH MUST CONTAIN `main`'s TIP TO MERGE. This
# control REPORTS that state before it spends a second on the gate, and never
# repairs it: rebasing on your behalf rewrites work this run never verified,
# and would hand somebody else's commits a green they did not earn. GitHub is
# the authority on the merge and refuses a stale branch by itself.
#
# USAGE
#   scripts/land.sh <message-file>
#   FOUNDER_HELD='path/one
#   path/two' scripts/land.sh <message-file>
#
#   Paths are spelled EXACTLY as `git status --porcelain` prints them — an
#   untracked directory is `crucible/`, not its members. A refusal prints
#   git's own spelling so it can be copied verbatim.
#
#   THE MESSAGE MUST DECLARE ITS BASIS. Its last paragraph carries
#   `Landing-Basis:` — `founder <YYYY-MM-DD> · …` or `unattended · …` —
#   contiguous with the session and attribution trailers, no blank line
#   between them. §0a refuses without one, before anything is staged. Ruling 13
#   of 2026-09-12 replaced the door's approving review with three conditions
#   together — a green suite, a checker that did not build the change, and this
#   declaration; this is the third (rulings 12 and 13 of 2026-09-12).
#
#   THE BRANCH NAME IS DERIVED FROM THE MESSAGE, never typed. Measured over
#   this repo's last 40 subjects: 40 distinct slugs at a 60-character cap,
#   zero collisions. A typed name is one more thing a hand can get wrong in
#   the one way that matters — `scripts/land.sh msg main` — and deriving it
#   makes that guard REACHABLE BY AN HONEST INPUT (a subject that slugifies
#   to `main`) instead of only by mutating this file. Collisions are loud,
#   never silent: a local branch of that name refuses, and so does a remote.
#
#   LAND_VERIFY — replaces the three real verification commands with one
#   shell command. It exists so the witness can drive this script honestly
#   without a container farm. It is DISCLOSED LOUDLY on every run that uses
#   it and it DISABLES EVERY REMOTE ACT — the fetch, the push, the pull
#   request — so an overridden run can never reach shared history. That is
#   its whole guard; a hand with a shell has other ways to lie, and this file
#   does not pretend otherwise.
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail

die() { printf '\n%s\n' "$*" >&2; exit 1; }
say() { printf '%s\n' "$*"; }

MSGFILE="${1:-}"
[ -n "$MSGFILE" ] || die "land: ✗ usage: scripts/land.sh <message-file>"
[ -f "$MSGFILE" ] || die "land: ✗ message file not found: $MSGFILE"
MSGFILE="$(cd "$(dirname "$MSGFILE")" && pwd)/$(basename "$MSGFILE")"

cd "$(git rev-parse --show-toplevel)"
say "== land: THE LANDING CONTROL (MX-06) =="
say "   repo $(pwd)  branch $(git rev-parse --abbrev-ref HEAD)  tip $(git rev-parse --short HEAD)"

# ── status parsing ───────────────────────────────────────────────────────────
# `git status --porcelain -z` emits NUL-terminated `XY path` records; an R/C
# record is followed by one extra field, its original path. X is the index
# column, Y is the WORKING-TREE column — Y != ' ' is precisely "this path's
# disk bytes are not in the index", which is the residue the binding measures.
# ponytail: NUL-delimited, so a space, a quote or a newline in a path is a
# non-event; the two-field R/C record is the only shape needing a look-ahead.
ST_ALL=()      # every dirty path, index side or worktree side
ST_RESIDUE=()  # paths whose WORKING TREE differs from the INDEX
read_status() {
  local recs=() rec code path i=0
  while IFS= read -r -d '' rec; do recs+=("$rec"); done \
    < <(git status --porcelain -z)
  ST_ALL=(); ST_RESIDUE=()
  while [ $i -lt ${#recs[@]} ]; do
    rec="${recs[$i]}"; code="${rec:0:2}"; path="${rec:3}"; i=$((i + 1))
    ST_ALL+=("$path")
    case "${code:0:1}" in
      # An R/C record carries a second field, the ORIGINAL path. CONSUME IT,
      # NEVER STAGE IT — measured 2026-08-19: `git status` only reports R at
      # all once the rename is ALREADY in the index, so the old path is gone
      # from disk and `git add :(literal)old` dies "did not match any files",
      # taking the whole staging step with it. An UNSTAGED rename is reported
      # as ` D old` + `?? new`, two ordinary records this loop already
      # handles. So the orig field is never a path that needs staging, and
      # treating it as one refused a landing that was perfectly lawful.
      R|C) i=$((i + 1)) ;;
    esac
    [ "${code:1:1}" = " " ] || ST_RESIDUE+=("$path")
  done
}

# ponytail: linear membership scan. The sets are tree-sized (tens), and a
# bash-3.2-safe file keeps this runnable on a stock macOS /bin/bash.
contains() {
  local needle="$1"; shift
  local item
  for item in "$@"; do [ "$item" = "$needle" ] && return 0; done
  return 1
}

# ── 0a · THE DECLARED BASIS — the landing's first refusal ────────────────────
#
# NOT "before anything is read", which this file contradicts:
# two `die`s precede it (a missing or absent message file) and three
# repository reads precede it — `git rev-parse --show-toplevel`, `--abbrev-ref
# HEAD` and `--short HEAD`, whose values are printed. What is exactly true is the
# wording of §4.9 of `exchange/THE_HANDOFF.md`: before a path is staged, before
# the tree is derived, and before the gate runs.
#
# The founder lifted the door's APPROVAL requirement on 2026-09-12 (ruling 12).
# What a refusal is instead is ruling 28 of 2026-09-13, recorded at
# `exchange/STANDING_AUTHORITY.md`: a checker that judges and refuses "always
# blocks, with no override below him". That binds the hands that merge;
# it says nothing about what GitHub enforces at the merge. The required
# approving review on `main` went from 1 to 0, and a landing stopped merging on
# an identity's APPROVE. Ruling 13 named what replaces it — *"A landing merges
# when the suite is green, a checker that did not build it has signed, and the
# landing declares its basis in its own commit."* This is the third of those
# three, and it is refused HERE, in the same zero seconds as the branch name,
# because a landing that cannot end must not run a gate.
#
# IT IS A GIT TRAILER, AND THAT IS THE WHOLE DESIGN DECISION. `git
# interpret-trailers --parse` is the parser every checker downstream uses, and
# it reads ONLY the message's LAST PARAGRAPH. Measured on the five commits
# landed before this control changed, that parser returned exactly ONE trailer
# on each — `Co-authored-by:` — because `Claude-Session:` sat above a blank
# line and fell outside git's trailer block, while `exchange/THE_HANDOFF.md`
# §4.9 claimed two. A declaration git cannot parse is not machine-checkable, so
# the declaration, the session and the attribution go in one unbroken final
# paragraph or this refuses.
#
# TWO BASES AND NO OTHERS. `founder <YYYY-MM-DD>` is his live word with the date
# he gave it. `unattended` is the hand acting alone under ruling 19 of
# 2026-09-13 — a green oracle, a checker that did not build it signed, and this
# declaration. A third word is not a basis; it is a sentence, and this control
# does not read sentences.
# WHAT THIS BLOCK REACHES, counted over every command substitution and pipeline
# between here and `-- 0a · basis declared`: five external programs — `git`,
# `python3`, `tr`, `head` and `sed`. It runs before the `gh` precondition, and
# the witness drives that step on a minimal PATH symlinking nine names — `bash`,
# `git`, `dirname`, `basename`, `head`, `tr`, `sed`, `cut` and `python3`; the
# three beyond `bash` and the five are external files, not builtins. So the
# thing testing this block knows its dependency set.
#
# This block does not parse the trailer block. `evals/check_landing.py --message`
# does, and check 1 and check 3 read the same function.
READER="evals/check_landing.py"

# The first bytes of the reader's stderr when it refuses a message. Held equal to
# `MESSAGE_REFUSAL_MARKER` in evals/check_landing.py by a witness.
READER_REFUSED="check_landing --message: REFUSED"

# TWO ANSWERS ARE ACCEPTED BY SHAPE; EVERYTHING ELSE IS AN INABILITY.
#
#   exit 0, exactly one non-empty line on stdout        -> the declaration
#   exit 1, stderr whose FIRST LINE IS $READER_REFUSED  -> the message was refused
#   anything else                                       -> COULD NOT RUN
#
# The third arm is not a list of statuses. Exit 1 is reached by a named refusal
# and by every way a Python program can die, so a list of the ways to die can
# never be complete; the two accepted answers are recognised positively and the
# rest is the complement.
# stderr goes to a fixed path under the repository's own `.git/`, which git
# never stages. The redirection below truncates it, so each run overwrites the
# last and nothing has to delete it.
_0A_ERR="$(git rev-parse --absolute-git-dir)/land-0a-stderr.txt"

_0A_OUT=""
_0A_RC=0
_0A_OUT="$(python3 "$READER" --message "$MSGFILE" 2>"$_0A_ERR")" || _0A_RC=$?

# ONE NON-EMPTY LINE, decided with builtins and `tr`. `$( )` strips trailing
# newlines, so stdout holds one line exactly when it carries no newline and is
# not all whitespace.
_0A_ONELINE=no
case "$_0A_OUT" in
  *"
"*) : ;;
  *) [ -n "$(printf '%s' "$_0A_OUT" | tr -d '[:space:]')" ] && _0A_ONELINE=yes ;;
esac
_0A_FIRST="$(head -n 1 "$_0A_ERR" 2>/dev/null || true)"

if [ "$_0A_RC" = 0 ] && [ "$_0A_ONELINE" = yes ]; then
  DECL="$_0A_OUT"
elif [ "$_0A_RC" = 1 ] && [ "$_0A_FIRST" = "$READER_REFUSED" ]; then
  die \
"land: ✗ REFUSED — the message does not declare one basis this campaign can read.

$(sed 's/^/     /' "$_0A_ERR")

     Every landing declares whose word it acts under, in its own commit, as a
     GIT TRAILER — a key in the message's LAST PARAGRAPH, with no blank line
     between it and the trailers beneath it:

       Landing-Basis: founder <YYYY-MM-DD> · <what he said, and where>
       Claude-Session: https://claude.ai/code/session_...
       Co-Authored-By: <the hand>

     or, for a landing the hand makes alone under ruling 19 of 2026-09-13:

       Landing-Basis: unattended · green oracle; <checker> signed; <what>

     A key above a BLANK LINE is not in git's trailer block and is not parsed,
     however much it looks like one. That is the shape five named commits had:
     the parser returned exactly one trailer on each of
     0358020, 5cfa88f, 08dd625, 1990365 and 6bcfb75. It is NOT a universal over
     the repository: measured at main = eb18e29, 51 commits parse zero, 173
     parse one and 515 parse two or more, which sums to the 739 that
     \`git rev-list --count HEAD\` reports there. The tree is named because the
     number moves with it — this landing's own commit parses three and joins the
     last bucket."
else
  die \
"land: ⚠ COULD NOT RUN — the reader gave neither of the two answers this control
     accepts. Exit status $_0A_RC, one non-empty line on stdout: $_0A_ONELINE,
     stderr $([ -s "$_0A_ERR" ] && echo "opening:" || echo "empty.")

$(sed 's/^/     /' "$_0A_ERR")

     This is NOT a judgement on your message. A declaration is exit 0 with one
     line on stdout; a refusal is exit 1 whose stderr has
     \"$READER_REFUSED\" as its whole first line. Nothing was staged.

     \`$READER\` lands in the same commit as this file; python3 must be on
     PATH. Restore whichever is missing
     and run again."
fi

say "-- 0a · basis declared: $DECL"

# ── 0 · the held list: NAMES, never a pattern ────────────────────────────────
HELD=()
while IFS= read -r line; do
  [ -n "$line" ] || continue
  case "$line" in
    *"*"*|*"?"*|*"["*|":("*)
      die "land: ✗ REFUSED — FOUNDER_HELD carries what looks like a PATTERN: '$line'
     FOUNDER_HELD is a list of NAMES, one per line, spelled exactly as
     \`git status --porcelain\` prints them. A pattern filter is what
     dropped ARCHITECTURE.md and design/console/DESIGN.md on 2026-08-14." ;;
  esac
  HELD+=("$line")
done <<< "${FOUNDER_HELD:-}"

# ── 1 · derive the staging set FROM THE TREE ─────────────────────────────────
read_status
say ""
say "-- 1 · derived from the tree: ${#ST_ALL[@]} dirty path(s), ${#HELD[@]} declared held"
STAGE=()
for p in "${ST_ALL[@]}"; do
  if contains "$p" ${HELD[@]+"${HELD[@]}"}; then
    say "   held  $p"
  else
    STAGE+=("$p"); say "   stage $p"
  fi
done
for h in ${HELD[@]+"${HELD[@]}"}; do
  contains "$h" ${ST_ALL[@]+"${ST_ALL[@]}"} || die \
"land: ✗ REFUSED — FOUNDER_HELD names '$h', which the tree does not carry as
     a dirty path. A stale held list is how a real change gets held by
     accident. Spell it as \`git status --porcelain\` prints it, or drop it."
done
[ ${#STAGE[@]} -gt 0 ] || die "land: ✗ REFUSED — nothing to land (every dirty path is declared held)."

# ── 2 · stage exactly that set ───────────────────────────────────────────────
for p in "${STAGE[@]}"; do printf ':(literal)%s\0' "$p"; done \
  | git add --pathspec-file-nul --pathspec-from-file=-
say "-- 2 · staged ${#STAGE[@]} path(s)"

# ── 3 · THE BINDING ──────────────────────────────────────────────────────────
# Residue must equal the declared held list EXACTLY, both directions. This is
# the whole control, and it is asked TWICE: once before a single second of
# verification (so a narrowed staging set can never buy a green), and once
# after (so a tree that moved under a long gate cannot either).
bind() {
  local when="$1" p h
  read_status
  BAD=(); MISSING=()
  for p in ${ST_RESIDUE[@]+"${ST_RESIDUE[@]}"}; do
    contains "$p" ${HELD[@]+"${HELD[@]}"} || BAD+=("$p")
  done
  for h in ${HELD[@]+"${HELD[@]}"}; do
    contains "$h" ${ST_RESIDUE[@]+"${ST_RESIDUE[@]}"} || MISSING+=("$h")
  done
  if [ ${#BAD[@]} -gt 0 ] || [ ${#MISSING[@]} -gt 0 ]; then
    {
      printf '\nland: ✗ REFUSED — THE STAGED SET IS NOT THE VERIFIED TREE (%s).\n\n' "$when"
      for p in ${BAD[@]+"${BAD[@]}"}; do
        printf '     OMITTED FROM STAGING, NOT DECLARED HELD:  %s\n' "$p"
      done
      for h in ${MISSING[@]+"${MISSING[@]}"}; do
        printf '     DECLARED HELD BUT FULLY STAGED/CLEAN:     %s\n' "$h"
      done
      printf '
     A commit records the INDEX; the oracle reads the WORKING TREE. Every
     path above is a place those two disagree without the operator having
     said so by name, which is exactly the 2026-08-14 shape: verify the
     tree, commit a narrower list, and every green afterwards is a
     statement about bytes nobody committed.

     NOTHING WAS COMMITTED. Either stage the paths above, or declare them
     in FOUNDER_HELD by name.\n'
    } >&2
    exit 1
  fi
  say "-- $when · BINDING HOLDS · working tree ≡ index, except the ${#HELD[@]} declared held path(s)"
}
bind "3 · before verification"

# ── 3b · NAME THE BRANCH, and earn every refusal it can earn, before the gate ─
# BASE is the protected trunk: the pull request's base, and the one name a
# landing may never become. A literal, because it is not a knob — an env
# override here is a bypass with no logging, the same class loop.sh refused
# for CANON.
BASE=main
# ponytail: `tr` is the whole slugifier. Lowercase, every non-alnum byte to a
# dash (a multibyte character is simply several dashes), squeeze, trim, cap.
# LC_ALL=C so the ranges mean bytes on every laptop and every runner.
BRANCH="$(head -n 1 "$MSGFILE" \
  | LC_ALL=C tr '[:upper:]' '[:lower:]' \
  | LC_ALL=C tr -c 'a-z0-9' '-' \
  | LC_ALL=C tr -s '-' \
  | sed 's/^-*//; s/-*$//' \
  | cut -c1-60 | sed 's/-*$//')"
say ""
say "-- 3b · branch derived from the message: $BRANCH"
[ -n "$BRANCH" ] || die \
"land: ✗ REFUSED — the message's first line carries no letter or digit, so it
     derives no branch name. The branch is the message; give it a subject a
     human can read back."
[ "$BRANCH" != "$BASE" ] || die \
"land: ✗ REFUSED — the derived branch name is '$BASE', the protected trunk.
     A landing commits to a BRANCH and reaches '$BASE' only through a pull
     request a named human merges. Rename the subject."
if git show-ref --verify --quiet "refs/heads/$BRANCH"; then die \
"land: ✗ REFUSED — a local branch '$BRANCH' already exists.
     Two landings with the same subject is the one collision this derivation
     can produce, and it refuses rather than appending this commit to work
     that earned a different green. Rename the subject, or delete the branch."
fi

NOT_CURRENT=""
if [ -z "${LAND_VERIFY:-}" ]; then
  command -v gh >/dev/null 2>&1 || die \
"land: ✗ REFUSED — \`gh\` is not on PATH, and the landing ends in a pull
     request. Caught here rather than after the gate has run."
  git fetch -q origin "$BASE"
  if git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then die \
"land: ✗ REFUSED — origin already carries a branch '$BRANCH'.
     Pushing onto it would add this commit to a branch whose pull request was
     reviewed as something else. Rename the subject."
  fi
  # `strict: true`: the branch must contain origin/$BASE's tip to merge.
  # REPORTED, never repaired — see the header. Measured now, before the gate,
  # so a stale tree costs a rebase and not a rebase plus a gate.
  if git merge-base --is-ancestor "origin/$BASE" HEAD; then
    say "   current with origin/$BASE ($(git rev-parse --short "origin/$BASE"))"
  else
    NOT_CURRENT=1
    say "   ⚠ NOT CURRENT with origin/$BASE ($(git rev-parse --short "origin/$BASE"))"
    say "     The pull request will open and CI will run, but the protection's"
    say "     \`strict: true\` refuses the merge until this branch contains that"
    say "     tip. This control does not rebase for you: it would rewrite work"
    say "     no gate here verified. Landing anyway; the report repeats at the"
    say "     end."
  fi
fi

# ── 4a · A26's SEAM — LAND_SELECTION, one disclosed input, added 2026-11-03 ─────
# The founder's ruling A26: CI's full run on the pull request is the gate of
# record, and the local step may run the landing engine's saved selection (the
# test modules the changed paths reach, and the guard set) in place of the full
# oracle. This seam replaces ONE line below — `python3 evals/run_evals.py` —
# and reads its own input once, before the web legs; nothing else moves: the
# binding, the order of this file's steps, the web legs, the fetch, the push
# and the pull request are this file's own, as without it. LAND_VERIFY, its
# words and its guard are untouched; with LAND_VERIFY set this seam is never
# read.
#
# Its input is DATA, never shell: a file at a fixed place under this
# repository's own `.git/` (which git never stages), and the sha256 of the
# bytes the engine's gate wrote there, passed in LAND_SELECTION_SHA256 (this
# process's environment, which no code run below can change). The seam reads
# the file ONCE, before the web legs run any of the unit's code, refuses unless
# the bytes read are the ones the gate wrote, and keeps them in memory: the
# runner is fed that copy on its stdin, never the file. After the web legs the
# file is hashed again, and a file that moved stops this run RED, nothing
# committed. The selection binds itself to HEAD and to the index tree verified
# here, and every entry must match one of two patterns (a test module of the
# suite, or an oracle row by name; tools/landing/selection.py holds the same
# patterns, and a witness holds the two equal). It FAILS CLOSED: a missing,
# misplaced or symlinked file, bytes that are not the gate's, a header that
# does not bind this HEAD and this tree, any entry outside the patterns, an
# empty selection, or a run under CI each print why and run the full oracle,
# unchanged.
A26_USED=""
A26_SEL=""
a26_sha() { python3 -I -c 'import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest())'; }
a26_seam() {
  local f="$LAND_SELECTION" want tree="$1" bad
  want="$(git rev-parse --absolute-git-dir)/landing-selection.txt"
  if [ -n "${CI:-}${GITHUB_ACTIONS:-}" ]; then
    say "   A26 seam REFUSED — a CI run never takes the seam; the full oracle runs"; return 1; fi
  if [ "$f" != "$want" ]; then
    say "   A26 seam REFUSED — LAND_SELECTION is not $want; the full oracle runs"; return 1; fi
  if [ -L "$f" ]; then
    say "   A26 seam REFUSED — $f is a symlink, not the file the gate wrote; the full oracle runs"; return 1; fi
  if [ ! -f "$f" ]; then
    say "   A26 seam REFUSED — no selection file at $f; the full oracle runs"; return 1; fi
  A26_SEL="$(cat "$f")"
  if [ "$(printf '%s\n' "$A26_SEL" | a26_sha)" != "${LAND_SELECTION_SHA256:-}" ]; then
    say "   A26 seam REFUSED — the file's sha256 is not LAND_SELECTION_SHA256, the gate's; the full oracle runs"; return 1; fi
  if [ "$(printf '%s\n' "$A26_SEL" | sed -n 1p)" != "a26-selection 1" ] \
     || [ "$(printf '%s\n' "$A26_SEL" | sed -n 2p)" != "base $(git rev-parse HEAD)" ] \
     || [ "$(printf '%s\n' "$A26_SEL" | sed -n 3p)" != "tree $tree" ]; then
    say "   A26 seam REFUSED — the selection does not bind this HEAD and this index tree; the full oracle runs"; return 1; fi
  if [ "$(printf '%s\n' "$A26_SEL" | sed -n '4,$p' | grep -c .)" = 0 ]; then
    say "   A26 seam REFUSED — the selection is empty; the full oracle runs"; return 1; fi
  bad="$(printf '%s\n' "$A26_SEL" | sed -n '4,$p' | LC_ALL=C grep -Evc '^(module packages\.spine\.tests\.test[a-z0-9_]*|check [a-z0-9-]+)$' || true)"
  if [ "$bad" != 0 ]; then
    say "   A26 seam REFUSED — $bad selection line(s) outside the two entry patterns; the full oracle runs"; return 1; fi
  return 0
}

# ── 4 · verify, with the index locked ────────────────────────────────────────
TREE_BEFORE="$(git write-tree)"
say "-- 4 · verifying · index tree $TREE_BEFORE"
if [ -n "${LAND_VERIFY:-}" ]; then
  printf '\n!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n'
  printf '!!! LAND_VERIFY OVERRIDE — THIS IS NOT THE REAL GATE.\n'
  printf '!!! running: %s\n' "$LAND_VERIFY"
  printf '!!! the push AND the pull request are DISABLED for this run.\n'
  printf '!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n\n'
  sh -c "$LAND_VERIFY" || die "land: ✗ RED — verification failed. Nothing committed."
else
  # 4a's seam is read HERE, before the web legs below run any of the unit's
  # code, so that code can neither choose nor shrink what the seam runs.
  if [ -n "${LAND_SELECTION:-}" ] && a26_seam "$TREE_BEFORE"; then A26_USED=1; fi
  # A FRESH CLONE COULD NOT GATE AT ALL UNTIL THIS LINE EXISTED. Measured on a
  # clone of this repository with no `web/node_modules`: `npm --prefix web test`
  # exits 127, `sh: vitest: command not found`, and the gate died before the
  # oracle ever ran. `web/package-lock.json` is tracked, so `ci` — not
  # `install` — is the command: it installs the LOCKED set and fails rather
  # than silently resolving a newer one.
  #
  # UNCONDITIONAL WITHIN THE REAL GATE — this is the `else` of the LAND_VERIFY
  # branch, so a run with LAND_VERIFY set installs nothing and runs that command
  # instead, dying RED if it fails; the override disables every remote act and is
  # disclosed loudly.
  # Unconditional here, not `[ -d web/node_modules ] ||`, and the reason is this
  # file's own subject. A warm `node_modules` that has drifted from the
  # lockfile makes the thing verified and the thing committed two different
  # states — the 2026-08-14 shape arriving through a dependency instead of
  # through a staging filter. It costs one install against the whole gate.
  npm --prefix web ci || die "land: ✗ RED — \`npm --prefix web ci\` failed; the web
     dependencies are not installed, so nothing below this line was verified.
     Nothing committed."
  npm --prefix web test  || die "land: ✗ RED — web tests failed. Nothing committed."
  npm --prefix web run build || die "land: ✗ RED — web build failed. Nothing committed."
  # 4a's seam: the one line it replaces is the next `python3 evals/run_evals.py`,
  # kept byte-identical (and so at the `else` indent below).
  if [ -n "$A26_USED" ]; then
    [ "$(a26_sha 2>/dev/null < "$LAND_SELECTION")" = "$LAND_SELECTION_SHA256" ] || die \
"land: ✗ RED — THE A26 SELECTION FILE MOVED WHILE THE WEB LEGS RAN THE UNIT'S CODE.
     The seam read it before them and holds the gate's copy, but whatever
     changed the file since, this run is not the one the gate handed over.
     Nothing committed."
    say "-- 4a · A26 SEAM: the local step runs the engine's saved selection (sha256 $LAND_SELECTION_SHA256, $(printf '%s\n' "$A26_SEL" | sed -n '4,$p' | grep -c .) entries), NOT the full oracle."
    say "   CI's full run on the pull request is the gate of record (the founder's ruling A26)."
    printf '%s\n' "$A26_SEL" | python3 -m tools.landing.selection run - || die "land: ✗ RED — the A26 selection failed. Nothing committed."
  else
  python3 evals/run_evals.py  || die "land: ✗ RED — the oracle failed. Nothing committed."
  fi
fi

TREE_AFTER="$(git write-tree)"
[ "$TREE_BEFORE" = "$TREE_AFTER" ] || die \
"land: ✗ REFUSED — THE INDEX MOVED WHILE THE VERIFICATION RAN.
     before $TREE_BEFORE
     after  $TREE_AFTER
     The commit would record a tree the oracle never saw. Nothing committed."
# The index is pinned; now the tree. A gate that mutates the repo it is
# measuring, or a second hand editing during a long run, makes the verdict
# partly about bytes the commit does not carry — the 2026-08-14 class
# arriving through TIME instead of through a filter. Measured 2026-08-19:
# a full gate here (vitest + tsc/vite + the 6-container sharded oracle +
# apply_harness) leaves EXACTLY ZERO new residue, so this costs no false
# refusals — and if a gate ever does start writing into the tree, being told
# loudly is the right outcome, not a thing to route around.
bind "4b · after verification"

# ── 5 · commit ON THE BRANCH — never on the base ─────────────────────────────
say "-- 5 · GREEN · index tree unchanged; committing on $BRANCH"
git checkout -q -b "$BRANCH"
# A POST-CONDITION ON HEAD, not a restatement of the checkout — the same shape
# as the binding, and reachable for the same reason: delete the line above and
# this one fires, with the commit still unmade. It is what makes "the commit
# is on a branch, and therefore the push cannot target the trunk" a checked
# fact rather than a reading of the code.
ON="$(git rev-parse --abbrev-ref HEAD)"
[ "$ON" = "$BRANCH" ] && [ "$ON" != "$BASE" ] || die \
"land: ✗ REFUSED — HEAD is on '$ON', not on the derived branch '$BRANCH'.
     The commit was NOT created. A landing commits to a branch; anything else
     is the direct write to the trunk this control exists to have stopped."
git commit -F "$MSGFILE"
SHA="$(git rev-parse --short HEAD)"

if [ -n "${LAND_VERIFY:-}" ]; then
  say "== land: COMMITTED $SHA ON BRANCH $BRANCH · PUSH AND PULL REQUEST SKIPPED (LAND_VERIFY override) =="
  exit 0
fi

# ── 6 · push the branch, open the pull request, and STOP ─────────────────────
# No refspec games and no force: HEAD was just asserted to be $BRANCH, and
# $BRANCH was refused if it equalled $BASE, so this cannot address the trunk.
git push -q -u origin "$BRANCH"
say "-- 6 · pushed $BRANCH"
# The pull request carries THE COMMIT'S OWN subject and body, read back out of
# the commit that was just made rather than re-read from the message file, so
# the PR says what the repository will record and not what was typed at it.
PR_URL="$(git log -1 --format='%b' | gh pr create \
  --base "$BASE" --head "$BRANCH" \
  --title "$(git log -1 --format='%s')" --body-file -)" || die \
"land: ✗ THE BRANCH IS PUSHED BUT THE PULL REQUEST DID NOT OPEN.
     Nothing is lost and nothing reached '$BASE'. Open it by hand:
       gh pr create --base $BASE --head $BRANCH --fill"

say ""
say "== land: PULL REQUEST OPENED — THE MERGE IS A NAMED HUMAN'S ACT =="
say "   commit  $SHA  on  $BRANCH"
say "   pr      $PR_URL"
say ""
say "   The gate above was the first witness; CI on the pull request is the"
say "   second, and IT IS NOT THE SAME ORACLE. This gate ran $(python3 -V 2>&1);"
say "   \`ai-code-gates.yml\` pins python-version 3.12, and a stdlib that moves"
say "   between them — \`unicodedata\`'s table did, on 2026-08-30 — reds there"
say "   and is silent here. A green gate is a NECESSARY witness, not a"
say "   sufficient one. Neither is a person. This control does not merge, by"
say "   decision — see this file's header."
if [ -n "$A26_USED" ]; then
  say ""
  say "   A26: the local step above ran the engine's selection, not the full oracle;"
  say "   CI's full run on this pull request is the gate of record."
fi
if [ -n "$NOT_CURRENT" ]; then
  say ""
  say "   ⚠ THIS BRANCH WAS NOT CURRENT WITH origin/$BASE when the gate began."
  say "     The protection's \`strict: true\` will refuse the merge until it is."
  say "     Update it deliberately, then re-run the gate on what you updated to."
fi
say ""
say "   watch:  gh pr checks --watch"
say "   merge:  gh pr merge --squash --delete-branch   # linear history required"
say "   return: git checkout $BASE && git pull"
