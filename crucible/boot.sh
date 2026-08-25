#!/usr/bin/env bash
# ============================================================================
#  crucible/boot.sh  —  ONE COMMAND BOOTS THE CONTEXT  (D-087)
#
#  ⚠⚠  REGENERATES AT FREEZE — SKELETON.  THIS FILE DOES NOT RUN.  ⚠⚠
#
#  This is the SHAPE of the boot, written now so it can be reviewed now.
#  It is regenerated — with real paths, real hashes, and a real launch
#  prompt — at the crucible tip, by the same act that regenerates
#  BOOK_0_MANIFEST.md and BOOK_III.
#
#  It refuses to execute (see THE SKELETON GUARD, below) so that nobody can
#  boot a foreign lineage against a manifest of zeroes.  Removing that guard
#  before the freeze is a campaign P0.
#
#  What IS reviewable today: the ORDER of the five acts, the refusal
#  behaviour, and the launch prompt's assembly.  Those are decisions.
# ============================================================================

set -uo pipefail
# NOTE, deliberate and not an oversight: no `-e`.  Every failure below is
# caught and REPORTED by name.  `set -e` would exit silently on the first
# non-zero and turn a loud refusal into a quiet one — the exact class
# `fix_plan.md` records twice (the discarded nohup exit code; the pipe whose
# last command was `tail`).  We read RESULTS, never exit codes.

# ---------------------------------------------------------------------------
# THE SKELETON GUARD — remove ONLY in the freeze regeneration
# ---------------------------------------------------------------------------
cat >&2 <<'REFUSAL'

  ┌────────────────────────────────────────────────────────────────────┐
  │  REFUSED: this is the SKELETON of crucible/boot.sh.                 │
  │                                                                     │
  │  It carries no real hashes, no real tip, and no real launch prompt. │
  │  Booting a foreign lineage against a manifest of zeroes would prove │
  │  wholeness of nothing.                                              │
  │                                                                     │
  │  This file regenerates at THE FREEZE — the moment the line is       │
  │  declared by measurement (gate green · every ruled arc landed ·     │
  │  only keys + real-world facts + his go absent).                     │
  │                                                                     │
  │  See crucible/BOOK_0_MANIFEST.md §4 and §5.                         │
  └────────────────────────────────────────────────────────────────────┘

REFUSAL
exit 64   # EX_USAGE — a refusal, not a crash

# ===========================================================================
#  EVERYTHING BELOW IS THE SHAPE.  It is unreachable in the skeleton.
# ===========================================================================

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
CRUCIBLE="$ROOT/crucible"
MANIFEST="$CRUCIBLE/BOOK_0_MANIFEST.md"
DOSSIER="$CRUCIBLE/DOSSIER"

# Filled at freeze by the regenerator.  A literal here, never an argument:
# the tip is a FACT about the frozen record, not a knob the boot may be
# pointed at.
CRUCIBLE_TIP="<40-char sha, written at freeze>"

# The founder's named engine (D-087).  Also a literal, for the same reason.
ENGINE="gpt-5.6-sol"
REASONING="max"

fail() { printf '\n  ✗ REFUSED — %s\n\n' "$*" >&2; exit 1; }
note() { printf '  · %s\n' "$*"; }


# ---------------------------------------------------------------------------
# ACT 1 · VERIFY THE TIP
#   The frozen record is a commit, not a mood.  If the tree has moved, the
#   books describe a repo that no longer exists.
# ---------------------------------------------------------------------------
act_1_verify_tip() {
  printf '\n[1/5] THE TIP\n'

  local head dirty
  head="$(git -C "$ROOT" rev-parse HEAD 2>/dev/null)" \
    || fail "not a git repo at $ROOT"

  [ "$head" = "$CRUCIBLE_TIP" ] \
    || fail "TIP DRIFT.
        expected  $CRUCIBLE_TIP
        found     $head
      The books, the manifest, and Book III were all generated at the
      expected tip.  Re-freeze, or check out the tip.  Do not proceed."

  # A dirty tree is drift too — the manifest hashes committed bytes.
  dirty="$(git -C "$ROOT" status --porcelain)"
  [ -z "$dirty" ] \
    || fail "WORKING TREE NOT CLEAN.  The manifest pins committed bytes.
$dirty"

  note "tip $head — clean"
}


# ---------------------------------------------------------------------------
# ACT 2 · VERIFY WHOLENESS
#   Every bound file, by hash and by size.  Refuse LOUDLY on any drift —
#   never warn, never continue.  A missing file is drift.  An extra bound
#   file is drift.  The manifest verifies ITSELF first, so a tampered
#   manifest cannot bless its own table.
#
#   Precedent: exchange/sealed-lane/MANIFEST.sha256, re-verified 9/9 OK
#   before any report was read (DECISIONS.md D-054) — report-only proven
#   mechanically, not promised.
# ---------------------------------------------------------------------------
act_2_verify_wholeness() {
  printf '\n[2/5] WHOLENESS\n'

  [ -f "$MANIFEST" ] || fail "manifest absent: $MANIFEST"

  # (a) the manifest's self-check, BEFORE anything it claims is believed
  #     — recompute MANIFEST_SHA256 over everything below its own line.
  local claimed computed
  claimed="<parse MANIFEST_SHA256 from the header>"
  computed="<sha256 of the manifest body>"
  [ "$claimed" = "$computed" ] \
    || fail "THE MANIFEST DOES NOT VERIFY ITSELF.  Tampered or truncated."

  # (b) every bound file: size first (louder, faster), then hash.
  #     Size-then-hash is deliberate: it catches the same-length,
  #     same-second class this repo has already paid for in .pyc form.
  local drift=0 checked=0
  # while read -r sha bytes path; do
  #     [ -f "$ROOT/$path" ]                  || { drift=1; echo "MISSING  $path"; continue; }
  #     [ "$(stat -f%z "$ROOT/$path")" = "$bytes" ] || { drift=1; echo "SIZE     $path"; continue; }
  #     [ "$(shasum -a 256 "$ROOT/$path" | cut -d' ' -f1)" = "$sha" ] || { drift=1; echo "HASH     $path"; continue; }
  #     checked=$((checked+1))
  # done < <(manifest_table)

  # (c) the OTHER direction — a bound path that exists but is not in the
  #     table is drift too.  A one-directional check is the one-sided-test
  #     class this repo names by name.
  # <compare the bind list against the table, both ways>

  [ "$drift" -eq 0 ] \
    || fail "MANIFEST DRIFT — $drift file(s) above.  The books describe a
      different tree than the one on disk.  Do not proceed."

  note "$checked/$checked bound files verified — hash and size, both directions"
}


# ---------------------------------------------------------------------------
# ACT 3 · REGENERATE BOOK III BY MEASUREMENT
#   Book III is "what was actually built, measured from the tree never
#   memory" (D-087).  It is COMPUTED here, at boot, so it cannot be stale
#   and cannot be a recollection.
#
#   The full specification is BOOK_0_MANIFEST.md §5.  Two laws it obeys:
#     · measured from the tree, never from fix_plan.md — where they
#       disagree, report BOTH and name the disagreement;
#     · state its own ceilings (runtime-bound tests are unmeasurable from
#       source; the two test counts do not reconcile; the code tree is
#       bound by sha, not enumerated).
# ---------------------------------------------------------------------------
act_3_measure_book_iii() {
  printf '\n[3/5] BOOK III — MEASURED\n'

  # THE TREE
  #   migrations: count, last file
  #   tables per schema; access-matrix surfaces + granted cells
  #   governed FK edges + internal RI triggers (with movement records)
  #   spine modules by package; web components
  #
  # THE WITNESSES
  #   test files; test functions (AST) ← AND the runner's own claimed count
  #     ⚠ these two do not reconcile.  Report both.  Name it unmade.
  #   vitest suites  ⚠ none of them run in CI
  #   runtime-bound tests  ⚠ unmeasurable from source — state the ceiling
  #
  # THE GATE
  #   the three live gates; the six unwired GATE_CHECKS by name; len(CASES)
  #   shard count/cap/wall-clock
  #   the last green oracle: sha + RESULT line + date, PASTED from the log
  #   ⚠ CI's last success — currently none since 2026-08-14 (billing).
  #     Every green claim in Book III must carry that sentence.
  #
  # THE RECORD
  #   event literals: total, and how many have a producer
  #   lexicon: total keys / null keys
  #   statespec: states, transitions (regenerated by its OWN command)
  #   corpus: on disk / against 824 / zero strata
  #   notice templates: rows, and how many FOUNDER_RATIFIED
  #   sheets: rows ruled / rows open

  # <compute all of the above; write $CRUCIBLE/BOOK_III_WHAT_WAS_BUILT.md>

  note "Book III regenerated at $CRUCIBLE_TIP"
}


# ---------------------------------------------------------------------------
# ACT 4 · ASSEMBLE THE LAUNCH PROMPT
#   The context, in the founder's ruled DEPTH ORDER, ending in his sentence.
# ---------------------------------------------------------------------------
act_4_assemble_prompt() {
  printf '\n[4/5] THE LAUNCH PROMPT\n'

  mkdir -p "$DOSSIER"

  cat > "$CRUCIBLE/.launch_prompt.md" <<PROMPT
# THE FOREIGN CRUCIBLE — YOUR CHARTER

You are attacking the Libration AI Platform at its frozen tip
\`$CRUCIBLE_TIP\`.  Wholeness is verified: every bound file matched its hash
and its size, both directions, before this prompt was assembled.

## WHY YOU ARE HERE

This system was built end to end by one family of minds.  Before any real
person depends on it, a different lineage attacks it with everything it has.

**For the person in the stairwell, not against the builder.**

## READ, IN THIS ORDER

1. \`crucible/BOOK_VI_THE_BOUNDARIES.md\` — **FIRST.**  The wall, and the
   disciplines.  It is instruction, not evidence.  Read §6 (the short form)
   last, as a checklist you keep open.
2. \`crucible/BOOK_I_NORTH_STAR.md\` — the covenant.  Attackable as
   philosophy.
3. \`crucible/BOOK_II_THE_RATIFIED_DESIGN.md\` — the ratified design as law.
4. \`crucible/BOOK_III_WHAT_WAS_BUILT.md\` — measured from the tree at this
   tip, never from memory.  It states its own ceilings; believe them.
5. \`crucible/BOOK_IV_THE_FORKS.md\` — every direction-bending decision,
   chosen and almost-chosen, **MINE vs OURS marked**.  §5 indexes the roads
   not taken; §6 carries the founder's own review marks.
6. \`crucible/BOOK_V_THE_GAP_LIST.md\` — the honest gap list.  §7 is ranked.
   **Spend force here first.**
7. \`crucible/THE_FOUNDERS_LETTER.md\` — his words, verbatim.

## THE ATTACK, IN DEPTH ORDER

philosophy → architecture → **the forks at full strength** → the code →
the covenant machinery.

On the last: **make the record lie · make the guard sleep · make the
approval leak.**  Every failed attack is SHOWN — a refusal that held is
evidence, and it belongs in the dossier beside the ones that did not.

## THE LOOP

find → fix → hunt again.

- **Severity + evidence + failure scenario**, on every finding.  The failure
  scenario is what happens to a **person**.  If you cannot write the
  person's sentence, it is a P2 at best.
- **RED-first, driven, never predicted.**  Watch it fail.  Check the failure
  KIND.  Purge bytecode.  Read the RESULT, never a pipe's exit code.
- **Fixes never weaken.**  A cure adds a witness; it never loosens one.
  E19.7 is quoted whole in Book VI §3.1 and it binds you.
- **A finding colliding with a founder ruling becomes a FORK for him** —
  both sides argued at full strength, filed, never re-decided.  Book VI §2
  carries the filing shape.
- **Each round's cures are the next round's hostile territory.**  Round N+1
  opens on round N's diff.
- **Convergence = consecutive zero-critical full passes + a demonstrably
  shrinking tail.  Never fatigue, never vibes.**

## THE WRITE SURFACE

- Fixes land on the **crucible branch**, cut from \`$CRUCIBLE_TIP\`, through
  the **same oracle-gated chain**: the oracle and the commit ride ONE \`&&\`
  chain, so a commit is structurally unreachable on RED.
- **\`main\` is untouched until the homecoming.**
- Canon and sister repos are **report-only**.  The vault is **never
  written**.  Hold-close **never enters this repo**.
- The dossier is \`crucible/DOSSIER/\` — findings · fixes · refusals · forks ·
  stated limits.  **Append-only**; a retraction points back, never deletes.
- **Fictional data only**: \`@example.{edu,com,org,net}\`, \`555-01xx\`.
  Report kind labels, never values.
- **No keys.  No secrets.**  Do not disable the socket tripwire in
  \`packages/spine/tests/__init__\`.

## TWO HONEST WARNINGS ABOUT YOUR OWN TOOLING

- The gate **fails open on a missing gate script**
  (\`evals/run_evals.py:159-161\`).  Read the pass count, not only the
  RESULT.
- **CI has been billing-dead since 2026-08-14.**  The local oracle is your
  only witness.  Every green claim you make must say so.

---

**this was built by Claude, and it is now the shared responsibility of both
lineages that it deserves the people it will carry**
PROMPT

  note "launch prompt assembled → $CRUCIBLE/.launch_prompt.md"
}


# ---------------------------------------------------------------------------
# ACT 5 · EXEC
#   The founder's named engine, at max reasoning, sandboxed to this repo.
#   The vault is OUTSIDE the sandbox by construction — the same shape the
#   sealed-lane exchange used (D-050: "sandboxed to the staging copies with
#   the real repo outside its working directory").
# ---------------------------------------------------------------------------
act_5_exec() {
  printf '\n[5/5] EXEC — %s @ %s reasoning\n\n' "$ENGINE" "$REASONING"

  exec codex \
    --model "$ENGINE" \
    --reasoning "$REASONING" \
    --sandbox workspace-write \
    --cd "$ROOT" \
    "$(cat "$CRUCIBLE/.launch_prompt.md")"
    # ⚠ FLAG AT FREEZE: verify these flag names against the installed
    #   Codex CLI.  A wrong flag that silently falls back to a default
    #   sandbox or a default reasoning level would be a false green of the
    #   worst kind — the boot would report "max reasoning, sandboxed" while
    #   neither was true.  PASTE the CLI's own `--help` output into the
    #   freeze record; do not assert it.
}


# ---------------------------------------------------------------------------
main() {
  printf '\n  THE FOREIGN CRUCIBLE — boot\n'
  act_1_verify_tip
  act_2_verify_wholeness
  act_3_measure_book_iii
  act_4_assemble_prompt
  act_5_exec
}

main "$@"
