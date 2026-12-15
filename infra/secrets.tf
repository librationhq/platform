# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# NAMES ONLY — the spec's exact five (§A.2): "Secrets Manager entries NAMES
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
  # 7-day recovery window on all six: a deleted name can be un-deleted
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

# Separate schema-owner migration credential (D-116 Q8 seam; infra/migrate.sh):
# name-only, value seated by his hand. Deliberately NOT in local.spine_env_secrets
# so neither App Runner nor Fargate runtimes can ever read the schema-owner DSN.
resource "aws_secretsmanager_secret" "migrate_database_url" {
  name                    = "SPINE_MIGRATE_DATABASE_URL"
  description             = "Schema-owner RDS connection string for the gated migration runner only (infra/migrate.sh). Deliberately separate from SPINE_DATABASE_URL and never exposed to app or worker runtimes."
  recovery_window_in_days = local.secret_recovery_days
}

locals {
  # The one runtime env contract, used verbatim by BOTH runtimes (App Runner
  # and the heartbeat task definition): env-var name -> secret ARN, by resource
  # reference only - no literal ARN exists anywhere in this tree.
  # SPINE_MIGRATE_DATABASE_URL is intentionally excluded.
  spine_env_secrets = {
    SPINE_SESSION_SECRET = aws_secretsmanager_secret.session_secret.arn
    FIREWORKS_API_KEY    = aws_secretsmanager_secret.fireworks_api_key.arn
    SPINE_DATABASE_URL   = aws_secretsmanager_secret.database_url.arn
    SPINE_TENANT_ID      = aws_secretsmanager_secret.tenant_id.arn
    SPINE_PAGE_BASE_URL  = aws_secretsmanager_secret.page_base_url.arn
  }
}

# ── Resource-based secret policies (TLS-only + runtime role fence) ───────────
# Every secret refuses non-TLS requests at the resource boundary, and
# block_public_policy = true rejects overly broad public policies at apply time.
data "aws_iam_policy_document" "secret_tls_only" {
  statement {
    sid     = "DenyInsecureTransport"
    effect  = "Deny"
    actions = ["secretsmanager:*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    resources = ["*"]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

resource "aws_secretsmanager_secret_policy" "runtime_secrets" {
  for_each = local.spine_env_secrets

  secret_arn          = each.value
  block_public_policy = true
  policy              = data.aws_iam_policy_document.secret_tls_only.json
}

# Defense-in-depth on SPINE_MIGRATE_DATABASE_URL: in addition to TLS-only
# transport, explicitly deny every non-deploy App Runner and ECS role at the
# resource boundary so an identity-policy mistake can never expose the
# schema-owner DSN to runtime workloads.
data "aws_iam_policy_document" "migrate_database_url_policy" {
  statement {
    sid     = "DenyInsecureTransport"
    effect  = "Deny"
    actions = ["secretsmanager:*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    resources = ["*"]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }

  statement {
    sid     = "DenyRuntimeRoles"
    effect  = "Deny"
    actions = ["secretsmanager:*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    resources = ["*"]

    # aws:PrincipalArn evaluates to the IAM role ARN for assumed-role sessions
    # and avoids IAM principal-propagation races or stale AROA unique IDs.
    condition {
      test     = "ArnEquals"
      variable = "aws:PrincipalArn"
      values = [
        aws_iam_role.apprunner_instance.arn,
        aws_iam_role.apprunner_ecr_access.arn,
        aws_iam_role.task_execution.arn,
        aws_iam_role.heartbeat_task.arn,
      ]
    }
  }
}

resource "aws_secretsmanager_secret_policy" "migrate_database_url" {
  secret_arn          = aws_secretsmanager_secret.migrate_database_url.arn
  block_public_policy = true
  policy              = data.aws_iam_policy_document.migrate_database_url_policy.json
}
