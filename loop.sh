#!/usr/bin/env bash
#
# loop.sh — the minimal agentic feedback loop. Materialized from 3_Engineering.md.
#
# Each iteration:
#   1. feed the per-loop instruction (extracted from the canon) to your agent —
#      it orients, does ONE item, tests it, verifies it, commits
#   2. run the oracle (the success condition the agent can't fake)
#   3. stop only when the agent signalled completion AND the oracle is green
#
# Usage:
#   export AGENT_CMD="<your agent CLI, headless/non-interactive>"
#   ./loop.sh
#
set -uo pipefail

# --- config (override via env) ----------------------------------------------
AGENT_CMD="${AGENT_CMD:?Set AGENT_CMD to your agent CLI headless command}"
# THE CANON IS A FIXED PATH, NEVER AN ENV OVERRIDE. An environment variable that
# repoints the reference document is a bypass with no logging. A plain assignment,
# so an exported value cannot reach it. Removed here, at `evals/run_evals.py`'s
# Card guard, and at its drift guard — all three sites, because the class is the
# bypass, not any one line. THIS THIRD SITE IS RATIFIED ON THE RECORD at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`): FO-1 order 5 covered the two oracle sites and expressly
# DEFERRED this one, and an earlier draft of this comment cited it anyway. A
# citation that does not resolve to a committed record is the defect that door
# caught; it is corrected here rather than quietly dropped.
CANON="3_Engineering.md"
PROMPT_FILE="${PROMPT_FILE:-}"          # optional override; default = extract from canon
SUCCESS_CMD="${SUCCESS_CMD:-python evals/run_evals.py}"   # must exit 0 when "done"
MAX_ITERS="${MAX_ITERS:-25}"            # hard iteration cap so you never run away
MAX_WALL_SECS="${MAX_WALL_SECS:-0}"     # wall-clock budget in seconds; 0 = no cap
# Token budgets cannot be metered tool-agnostically from bash — enforce them via your
# agent CLI budget flag. The wall-clock cap is the loop-level backstop.
SLEEP_SECS="${SLEEP_SECS:-2}"           # small backoff between loops
DONE_FILE="${DONE_FILE:-.loop_done}"    # agent writes this when it believes it is finished

# Sub-agent caps — exported so the per-loop instruction / harness policy can honor them.
export SUBAGENT_MAX_DEPTH="${SUBAGENT_MAX_DEPTH:-5}"
export SUBAGENT_MAX_CONCURRENT="${SUBAGENT_MAX_CONCURRENT:-8}"
export SUBAGENT_MAX_TOTAL="${SUBAGENT_MAX_TOTAL:-100}"
# ---------------------------------------------------------------------------

command -v git >/dev/null || { echo "git is required"; exit 1; }

# Resolve the per-loop instruction: PROMPT_FILE override, else the single source of
# truth — the markered block inside the canon. Exact-line matches so the embedded
# copy of this script inside the canon can never confuse the extraction.
MB='<!-- PER-LOOP-INSTRUCTION:BEGIN -->'
ME='<!-- PER-LOOP-INSTRUCTION:END -->'
get_prompt() {
  if [[ -n "$PROMPT_FILE" ]]; then
    cat "$PROMPT_FILE"
  else
    awk -v b="$MB" -v e="$ME" '$0==b{f=1;next} $0==e{f=0} f' "$CANON" \
      | grep -v '^```'
  fi
}
PROMPT_TEXT="$(get_prompt)"
[[ -n "$PROMPT_TEXT" ]] || { echo "✗ Could not resolve the per-loop instruction (markers missing in $CANON?)"; exit 1; }

rm -f "$DONE_FILE"
echo "▶ loop.sh | agent: $AGENT_CMD | cap: $MAX_ITERS iters | canon: $CANON"

for ((i=1; i<=MAX_ITERS; i++)); do
  echo ""
  echo "──────────── iteration $i/$MAX_ITERS ─────────────────────────────────"

  # Wall-clock budget check (the loop-level cost backstop).
  if [[ "$MAX_WALL_SECS" != "0" && "$SECONDS" -ge "$MAX_WALL_SECS" ]]; then
    echo "⛔ Hit wall-clock budget (${MAX_WALL_SECS}s) after $((i-1)) iterations."
    echo "   Inspect fix_plan.md and the diff; recover with: git reset --hard <good-commit>"
    exit 1
  fi

  # Checkpoint the current state so a bad iteration is always recoverable.
  git add -A >/dev/null 2>&1 || true
  git commit -m "loop: checkpoint before iteration $i" >/dev/null 2>&1 || true

  # 1) One agent pass. The trailing guard means a single agent error does not kill
  #    the loop — the next iteration recovers from durable state.
  printf '%s\n' "$PROMPT_TEXT" | $AGENT_CMD || true

  # 2) The oracle (independent of the agent claims).
  if $SUCCESS_CMD; then
    EVALS_PASS=1; echo "✓ oracle PASSED"
  else
    EVALS_PASS=0; echo "✗ oracle failed — will iterate"
  fi

  # 3) Two-key stop: agent completion signal AND a green oracle.
  if [[ -f "$DONE_FILE" && "$EVALS_PASS" == "1" ]]; then
    echo ""
    echo "✅ LOOP COMPLETE after $i iterations (agent signalled done + oracle green)."
    git add -A >/dev/null 2>&1 || true
    git commit -m "loop: complete after $i iterations" >/dev/null 2>&1 || true
    exit 0
  fi

  # Agent claimed done but the oracle disagrees: clear the claim and keep going.
  [[ -f "$DONE_FILE" && "$EVALS_PASS" != "1" ]] && { rm -f "$DONE_FILE"; echo "↺ agent said done but oracle red — continuing"; }

  sleep "$SLEEP_SECS"
done

echo ""
echo "⛔ Hit iteration cap ($MAX_ITERS) without completing. Inspect fix_plan.md and the diff."
echo "   Recover a known-good state with:  git reset --hard <good-commit>"
exit 1
