# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# NAMES ONLY — the spec's original five (§A.2): "Secrets Manager entries NAMES
# ONLY (SPINE_SESSION_SECRET · FIREWORKS_API_KEY · SPINE_DATABASE_URL ·
# SPINE_TENANT_ID · SPINE_PAGE_BASE_URL; values by his hand, §II.3)".
#
# There is NO aws_secretsmanager_secret_version resource in this tree and
# none may ever be added: a value in review text is a leak wearing a resource
# type. Values enter by HIS hand (DEPLOY_RUNBOOK §II.3), §IV-A step 2 confirms
# the services see them as env, and rotation is a re-set, never a rebuild
# (§IV-B, the SPINE_SESSION_SECRET law).
#
# The secret NAME equals the env-var name the code already reads — one
# contract, one spelling, both sides of the seam greppable by the same word.
# (FIREWORKS_API_KEY, not the runbook §II.3 table's Anthropic row: the §0
# RULED note corrects that row on its face — "the mind's key is
# **`FIREWORKS_API_KEY`** (D-094, `kimi-k3-us`) … not the Anthropic row as
# written".)

locals {
  # 7-day recovery window on all five: a deleted name can be un-deleted
  # inside a week; 0 (immediate) is a one-way door this text refuses to own.
  secret_recovery_days = 7
}

resource "aws_secretsmanager_secret" "session_secret" {
  name                    = "SPINE_SESSION_SECRET"
  description             = "Operator-session HMAC key. Minted at deploy by his hand (II.3): high-entropy random, straight into Secrets Manager. Rotation = re-set, nothing rebuilds."
  recovery_window_in_days = local.secret_recovery_days
}

resource "aws_secretsmanager_secret" "fireworks_api_key" {
  name                    = "FIREWORKS_API_KEY"
  description             = "The mind's funded key (D-094, kimi-k3-us; the 0 RULED note corrects the runbook's Anthropic row). Minted by his hand under amended E9.3 as a recorded act."
  recovery_window_in_days = local.secret_recovery_days
}

resource "aws_secretsmanager_secret" "database_url" {
  name                    = "SPINE_DATABASE_URL"
  description             = "The RDS connection string, composed at IV-A. THE Q8 SEAM: the NOBYPASSRLS app role's NAME rides inside this VALUE - the RLS posture arc lands before any apply, and the services connect as that lesser role, never the master."
  recovery_window_in_days = local.secret_recovery_days
}

resource "aws_secretsmanager_secret" "fold_database_url" {
  name                    = "SPINE_FOLD_DATABASE_URL"
  description             = "Worker-only fold connection. The founder provisions the direct spine_fold LOGIN and its secret value separately; neither API nor migration credential is a fallback."
  recovery_window_in_days = local.secret_recovery_days
}

resource "aws_secretsmanager_secret" "tenant_id" {
  name                    = "SPINE_TENANT_ID"
  description             = "The campus id - config-class value seated beside the secrets so the env contract has one home (II.3)."
  recovery_window_in_days = local.secret_recovery_days
}

resource "aws_secretsmanager_secret" "page_base_url" {
  name                    = "SPINE_PAGE_BASE_URL"
  description             = "The public base for member notice pages - fixed by the domain word (II.1, Q6: console.libration.ai)."
  recovery_window_in_days = local.secret_recovery_days
}

locals {
  # Shared names are explicit; the fold authority is added only to the
  # heartbeat's map. Values are resource references, never source text.
  spine_api_env_secrets = {
    SPINE_SESSION_SECRET = aws_secretsmanager_secret.session_secret.arn
    FIREWORKS_API_KEY    = aws_secretsmanager_secret.fireworks_api_key.arn
    SPINE_DATABASE_URL   = aws_secretsmanager_secret.database_url.arn
    SPINE_TENANT_ID      = aws_secretsmanager_secret.tenant_id.arn
    SPINE_PAGE_BASE_URL  = aws_secretsmanager_secret.page_base_url.arn
  }
  spine_worker_env_secrets = merge(local.spine_api_env_secrets, {
    SPINE_FOLD_DATABASE_URL = aws_secretsmanager_secret.fold_database_url.arn
  })
}
