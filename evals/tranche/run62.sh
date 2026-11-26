#!/usr/bin/env bash
# THE 62 — all six corpus files through the production pipeline on a FRESH
# campus (scratch container, the apply-harness pattern).
#
# COMMITTED AS REVIEWED CODE 2026-08-21 (Book II §8.4 D-2). MIND-RUNS ARE
# HELD on the founder's §5.1 fork (D-104): this script spends real money on a
# real provider, and running it is his call, not a gate's.
# ⟢ EVENT (2026-08-22): the hold above is SUPERSEDED for THE 62 by D-116 Q1
# — his ruling "Accept ~10%-to-human" resumes it at case 3; D-117 seats the
# preconditions (the compare() tightenings + the carry below). The sentence
# stands as history; the 824 and any OTHER paid run remain held on his word.
#
# THE KEY NEVER APPEARS IN THIS FILE, IN ANY ARGUMENT, OR IN ANY OUTPUT. It
# enters the process environment from `.env` at step 3 and nothing prints it;
# `router.build_call` reads it from the environment at build time, so no
# committed file anywhere holds it.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
C=spine-the62
# The same image the apply harness and the suite pin — never a container some
# hand happened to leave running.
IMAGE="$(python3 "$REPO/road/suite.py" image --tree "$REPO")"
OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"

# ⟢ THE CARRY (D-116 Q1 · D-117's resume precondition, 2026-08-22). His
# ruling resumes THE 62 at case 3 CARRYING cases 1-2. This script's dated
# default OUT meant a resume on any later day silently started FRESH and
# re-ran the carried cases (re-spend, re-grade); pointing OUT at the sealed
# stopped record would have the runner REWRITE a sealed file in place. So:
# the sealed record is never writable here, and when OUT does not exist yet
# the sealed results are copied forward so the resume guard sees them.
SEALED="$REPO/evals/records/the-62-2026-08-20-stopped.json"
if [ "$OUT" -ef "$SEALED" ] 2>/dev/null || [ "$OUT" = "$SEALED" ]; then
  echo "REFUSED: TRANCHE_OUT names the SEALED stopped record. Sealed records" >&2
  echo "are never written in place — leave TRANCHE_OUT unset and the carry"  >&2
  echo "below copies it forward, or name a fresh path."                       >&2
  exit 4
fi
if [ ! -f "$OUT" ] && [ -f "$SEALED" ]; then
  cp "$SEALED" "$OUT"
  echo "carry: cases 1-2 carried from $(basename "$SEALED") into $(basename "$OUT") (D-116 Q1: resume at case 3)"
fi

# 1 · fresh scratch container (clean cluster — cluster-level roles apply cleanly)
docker rm -f "$C" >/dev/null 2>&1 || true
docker run -d --name "$C" -e POSTGRES_PASSWORD=postgres \
  -p 127.0.0.1:5601:5432 "$IMAGE" >/dev/null
for _ in $(seq 1 60); do docker exec "$C" pg_isready -U postgres -q && break; sleep 1; done
docker exec "$C" pg_isready -U postgres

# 2 · the full migration chain, in order, ON_ERROR_STOP
for f in "$REPO"/db/migrations/*.sql; do
  docker exec -i "$C" psql -U postgres -v ON_ERROR_STOP=1 -q < "$f" \
    || { echo "MIGRATION FAILED: $(basename "$f")"; exit 3; }
done
echo "migrations applied: $(ls "$REPO"/db/migrations/*.sql | wc -l | tr -d ' ') (scratch cluster $C)"

# 3 · the key enters the process env only (never printed, never read aloud)
set -a; . "$REPO/.env"; set +a

# 4 · the run
export SPINE_DATABASE_URL="postgresql://postgres:postgres@127.0.0.1:5601/postgres"
export TRANCHE_FILES="danger_silence.json,tripwire_lanes.json,urgency_boundaries.json,duplicate_adjacent.json,channel_shapes.json,packet_blanks.json"
export TRANCHE_OUT="$OUT"
echo "out: $OUT"
exec python3 "$REPO/evals/tranche/run_tranche.py"
