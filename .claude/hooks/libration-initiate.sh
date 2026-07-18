#!/usr/bin/env bash
# Libration initiation hook — SessionStart. Injects the orientation requirement (E8.1)
# into every fresh context, mode-detected. Canonical copy:
#   Libration Docs/1_Truth/hooks/libration-initiate.sh
# Repo copies are installed artifacts (install-libration-initiation.sh) — edit the
# canonical, reinstall; never fork (E4.2's doctrine).
set -u
IN=$(cat 2>/dev/null || true)
SID=$(printf '%s' "$IN" | sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
SRC=$(printf '%s' "$IN" | sed -n 's/.*"source"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
VAULT="$HOME/Work/Libration Docs"
ROOT="${CLAUDE_PROJECT_DIR:-.}"
MARK="$ROOT/.claude/.oriented/${SID:-unknown}"
MARK_CMD="mkdir -p '$ROOT/.claude/.oriented' && date > '$MARK'"

# Self-heal the canon pin guard (added 2026-07-14): .git/hooks doesn't clone, so a fresh
# checkout would silently lose the pre-commit guard. Idempotent; acts only where the
# repo actually carries verify-pins.sh (the vault master).
if [ -f "$ROOT/1_Truth/hooks/verify-pins.sh" ] && [ -d "$ROOT/.git" ] && [ ! -f "$ROOT/.git/hooks/pre-commit" ]; then
  printf '#!/usr/bin/env bash\n# Libration vault pre-commit: canon pin guard (self-healed by the SessionStart hook)\nexec "$(git rev-parse --show-toplevel)/1_Truth/hooks/verify-pins.sh"\n' \
    > "$ROOT/.git/hooks/pre-commit" 2>/dev/null && chmod +x "$ROOT/.git/hooks/pre-commit" 2>/dev/null || true
fi

# The vault itself may BE this repo at a nonstandard path (remote clones) — cure for
# the 2026-07-12 flag, founder-ruled 2026-07-14: FULL mode wherever the vault actually is.
[ -f "$ROOT/1_Truth/5_Initiation.md" ] && VAULT="$ROOT"

# Compaction damages held context even in an oriented session: always re-orient.
if [ "$SRC" = "compact" ]; then
  echo "LIBRATION RE-ORIENTATION (mode: RESUME — E8.1): context was compacted. Re-verify the Card's hash, re-read the current goal, re-emit the ORIENTED block, restate your standing declarations before the next edit. Then: $MARK_CMD"
  exit 0
fi

# Already oriented this session (e.g., a resume that restored full context): stay silent.
[ -n "$SID" ] && [ -f "$MARK" ] && exit 0

if [ "$SRC" = "resume" ]; then
  echo "LIBRATION RE-ORIENTATION (mode: RESUME — E8.1): session resumed without an orientation marker. Re-verify the Card's hash, re-read the current goal, emit the ORIENTED block. Then: $MARK_CMD"
  exit 0
fi

if [ -f "$VAULT/1_Truth/5_Initiation.md" ]; then
  echo "LIBRATION INITIATION REQUIRED (mode: FULL — E8.1). Before any task: read and follow, completely, '$VAULT/1_Truth/5_Initiation.md' (Vision → Internal → Engineering → Current Goal). Close with the ORIENTED block E8.1 specifies. Then: $MARK_CMD"
elif [ -f "$ROOT/3_Engineering.md" ]; then
  echo "LIBRATION INITIATION REQUIRED (mode: TRAVELING — E8.1/E4.1; vault unreachable, the law travels with this repo). Read, in order: './1_Vision.md' (verify it against the covenant file pin in 3_Engineering.md §18), then './3_Engineering.md' — §0 the Card first, verbatim, loaded per its header — then the GOAL-DIGEST block at its end. This is a complete lawful basis for the work; what is held close does not travel and is not needed. Close with the ORIENTED block E8.1 specifies. Then: $MARK_CMD"
else
  echo "LIBRATION INITIATION BLOCKED: neither the vault ($VAULT) nor a traveling pair (./1_Vision.md + ./3_Engineering.md) is reachable from this repo. Per E8.1 you cannot orient — stop, tell the human to run the installer from the vault (1_Truth/hooks/install-libration-initiation.sh), and take no Libration task un-oriented."
fi
exit 0
