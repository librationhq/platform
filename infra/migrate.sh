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

# sha256 portably (linux: sha256sum; mac: shasum -a 256)
sha256_of() {
  if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1
  else shasum -a 256 "$1" | cut -d' ' -f1; fi
}

PSQL=(psql "$SPINE_MIGRATE_DATABASE_URL" -v ON_ERROR_STOP=1 -qtA)

# ── the ordered corpus (zero-padded names: lexicographic IS numeric) ────────
shopt -s nullglob
migrations=("$MIGRATIONS_DIR"/[0-9][0-9][0-9][0-9]_*.sql)
shopt -u nullglob
count=${#migrations[@]}
if (( count == 0 )); then
  echo "migrate: REFUSED. No migrations found under $MIGRATIONS_DIR" >&2
  exit 1
fi
echo "migrate: $count migration files (measured from the directory, never a pinned number)"

# ── 1 · apply in order + 2 · reconcile shas (the harness's own two moves) ───
for m in "${migrations[@]}"; do
  name="$(basename "$m")"
  version="${name%%_*}"
  "${PSQL[@]}" -f "$m"
  sha="$(sha256_of "$m")"
  # The harness's reconciliation, verbatim in shape (db/apply_harness.py):
  # each migration INSERTs its own row with an in-file placeholder sha
  # (0001's law); the runner then seats the true file sha.
  "${PSQL[@]}" -c "SET app.tenant_id = ''; UPDATE spine.schema_migrations SET file_sha256='${sha}' WHERE version='${version}';"
  echo "migrate: applied ${name} · sha reconciled ${sha:0:12}…"
done

# ── 3 · prove the ledger, don't trust the loop ──────────────────────────────
rows=$("${PSQL[@]}" -c "SET app.tenant_id = ''; SELECT count(*) FROM spine.schema_migrations;")
if [[ "$rows" != "$count" ]]; then
  echo "migrate: ✗ RED — schema_migrations has $rows rows; the directory has $count files." >&2
  exit 1
fi
mismatch=0
while IFS='|' read -r version dbsha; do
  [[ -z "$version" ]] && continue
  file=("$MIGRATIONS_DIR"/"${version}"_*.sql)
  localsha="$(sha256_of "${file[0]}")"
  if [[ "$dbsha" != "$localsha" ]]; then
    echo "migrate: ✗ sha mismatch at version $version (db ${dbsha:0:12}… ≠ file ${localsha:0:12}…)" >&2
    mismatch=1
  fi
done < <("${PSQL[@]}" -c "SET app.tenant_id = ''; SELECT version, file_sha256 FROM spine.schema_migrations ORDER BY version;")
if (( mismatch )); then
  echo "migrate: ✗ RED — the ledger and the files disagree; an unverified migration set is not green anywhere." >&2
  exit 1
fi

echo "migrate: ✓ $count applied, $rows rows reconciled, every sha matches its file."
