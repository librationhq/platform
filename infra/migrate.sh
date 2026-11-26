#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4).
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# THE PRODUCTION MIGRATION STEP (spec §A.3): psql-in-order over
# db/migrations/*.sql with ON_ERROR_STOP + schema_migrations reconciliation —
# "the harness's discipline without its docker" (db/apply_harness.py is the
# discipline's source; its scratch container is the part left behind).
#
# GATED, NEVER ON BOOT (spec §A.3): nothing in the image, the Dockerfile, or
# any service command references this file — the root Dockerfile's own words:
# "the production migration step (§III.3) is a separate, gated release act".
# It runs only when a hand sets the gate below, once per schema change
# (§IV-A step 3).
#
# THE COUNT IS MEASURED, NEVER TRUSTED: the runbook's "0001…0100 / 100 rows"
# is stale on its own terms (spec §A.3; 111 files at build-measure,
# 2026-08-23). This script counts the directory it is pointed at.
#
# ── THE Q8 SEAM (D-116 Q8: "The app connects as a NOBYPASSRLS role") ────────
# This script takes SPINE_MIGRATE_DATABASE_URL — DELIBERATELY NOT the app's
# SPINE_DATABASE_URL — because the two roles must diverge and this text must
# not assume today's posture is permanent:
#   · MIGRATIONS run as the schema owner (DDL needs it);
#   · THE APP connects as the lesser NOBYPASSRLS role that is NOT the table
#     owner (§IV-A step 3's check), whose name rides inside the
#     SPINE_DATABASE_URL secret VALUE (his hand, §II.3).
# Where the migrate DSN itself lives (a sixth Secrets Manager name, or
# composed at release time) is the Q8 arc's decision — OPEN, named in
# GATE_A_REVIEW_SHEET.md, not decided here.

set -euo pipefail

MIGRATIONS_DIR="${MIGRATIONS_DIR:-$(cd "$(dirname "$0")/.." && pwd)/db/migrations}"

# ── gate 1: the explicit release-act word — refuse to be a boot step ────────
if [[ "${RUN_GATED_MIGRATE:-}" != "I-AM-THE-GATED-RELEASE-STEP" ]]; then
  echo "migrate: REFUSED. This is a gated release step (DEPLOY_RUNBOOK §IV-A step 3)," >&2
  echo "migrate: never automatic, never on boot. To run it deliberately:" >&2
  echo "migrate:   RUN_GATED_MIGRATE=I-AM-THE-GATED-RELEASE-STEP SPINE_MIGRATE_DATABASE_URL=… $0" >&2
  exit 2
fi

# ── gate 2: the owner-role DSN, by its own name (the Q8 seam above) ─────────
if [[ -z "${SPINE_MIGRATE_DATABASE_URL:-}" ]]; then
  echo "migrate: REFUSED. SPINE_MIGRATE_DATABASE_URL is unset." >&2
  echo "migrate: (Deliberately NOT SPINE_DATABASE_URL — the app's role must not own tables; D-116 Q8.)" >&2
  exit 2
fi

command -v psql >/dev/null || { echo "migrate: psql not on PATH" >&2; exit 1; }

# Capture and validate the corpus before psql connects. The helper uses only
# Python's standard library; SQL still runs in order through psql.
command -v python3 >/dev/null || { echo "migrate: python3 not on PATH" >&2; exit 1; }
exec python3 -I -B "$(dirname "$0")/migrate.py" "$MIGRATIONS_DIR"
