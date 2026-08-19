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
# THE ORDER IS THE LAW. Derive → stage → BIND → verify → BIND again → commit.
# The first binding runs BEFORE verification, so a run whose staging is
# narrower than its tree spends zero seconds pretending to prove something.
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
# USAGE
#   scripts/land.sh <message-file>
#   FOUNDER_HELD='path/one
#   path/two' scripts/land.sh <message-file>
#
#   Paths are spelled EXACTLY as `git status --porcelain` prints them — an
#   untracked directory is `crucible/`, not its members. A refusal prints
#   git's own spelling so it can be copied verbatim.
#
#   LAND_VERIFY — replaces the three real verification commands with one
#   shell command. It exists so the witness can drive this script honestly
#   without a container farm. It is DISCLOSED LOUDLY on every run that uses
#   it and it DISABLES THE PUSH, so an overridden run can never reach shared
#   history. That is its whole guard; a hand with a shell has other ways to
#   lie, and this file does not pretend otherwise.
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

# ── 4 · verify, with the index locked ────────────────────────────────────────
TREE_BEFORE="$(git write-tree)"
say "-- 4 · verifying · index tree $TREE_BEFORE"
if [ -n "${LAND_VERIFY:-}" ]; then
  printf '\n!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n'
  printf '!!! LAND_VERIFY OVERRIDE — THIS IS NOT THE REAL GATE.\n'
  printf '!!! running: %s\n' "$LAND_VERIFY"
  printf '!!! the push is DISABLED for this run.\n'
  printf '!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n\n'
  sh -c "$LAND_VERIFY" || die "land: ✗ RED — verification failed. Nothing committed."
else
  npm --prefix web test  || die "land: ✗ RED — web tests failed. Nothing committed."
  npm --prefix web run build || die "land: ✗ RED — web build failed. Nothing committed."
  python3 evals/run_evals.py  || die "land: ✗ RED — the oracle failed. Nothing committed."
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

# ── 5 · commit exactly the staged set, then push ─────────────────────────────
say "-- 5 · GREEN · index tree unchanged; committing"
git commit -F "$MSGFILE"
if [ -n "${LAND_VERIFY:-}" ]; then
  say "== land: COMMITTED $(git rev-parse --short HEAD) · PUSH SKIPPED (LAND_VERIFY override) =="
else
  git push
  say "== land: COMMITTED AND PUSHED $(git rev-parse --short HEAD) =="
fi
