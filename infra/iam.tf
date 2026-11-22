# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# Spec §A.2: "IAM incl. GitHub OIDC federation for CI" — RD3-2's law: ZERO
# long-lived cloud keys in the repo's secrets page. Nothing in this file (or
# tree) carries an account id or a literal ARN: every ARN is a resource
# reference, resolved only in a real apply that cannot happen here.

# ── GitHub OIDC federation (RD3-2) ───────────────────────────────────────────
resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]

  # UNVERIFIED-BY-WIRE: the widely-published thumbprints for GitHub's OIDC
  # issuer, from training knowledge. Since 2023 AWS validates this issuer
  # against its own trusted CA store and the field is largely ceremonial,
  # but the API requires a value. The landing hand re-verifies at §IV-A.
  thumbprint_list = [
    "6938fd4d98bab03faadb97b34396831e3780aea1",
    "1c58a3a8518e8759bf075b76b750d4f2df264fcd",
  ]
}

data "aws_iam_policy_document" "deploy_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    # Only THIS repo, only main — the manual-dispatch workflow runs on the
    # ref it was dispatched on, and deploys dispatch from main only.
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:${var.github_repository}:ref:refs/heads/main"]
    }
  }
}

# The role .github/workflows/deploy-gate-a.yml assumes. ITS ARN IS THE
# WORKFLOW'S OWN GATE: until an apply mints it and HIS HAND seats that ARN as
# the repo variable GATE_A_OIDC_ROLE_ARN, every job in that workflow no-ops
# loudly (the demo-repo deploy.yml precedent: skips clean until he wires it).
resource "aws_iam_role" "deploy" {
  name               = "spine-gate-a-deploy"
  assume_role_policy = data.aws_iam_policy_document.deploy_trust.json
}

data "aws_iam_policy_document" "deploy_permissions" {
  # Push the ONE image.
  statement {
    sid       = "EcrLogin"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"] # this action accepts no narrower resource
  }
  statement {
    sid = "EcrPush"
    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:CompleteLayerUpload",
      "ecr:InitiateLayerUpload",
      "ecr:PutImage",
      "ecr:UploadLayerPart",
      "ecr:BatchGetImage",
      "ecr:GetDownloadUrlForLayer",
    ]
    resources = [aws_ecr_repository.spine.arn]
  }

  # Roll the two services forward (and back: §IV-B — "redeploy the previous
  # ECR tag … One command each").
  statement {
    sid       = "AppRunnerDeploy"
    actions   = ["apprunner:UpdateService", "apprunner:DescribeService", "apprunner:ListOperations"]
    resources = [aws_apprunner_service.api.arn]
  }
  statement {
    sid       = "EcsDeploy"
    actions   = ["ecs:UpdateService", "ecs:DescribeServices", "ecs:RegisterTaskDefinition", "ecs:DescribeTaskDefinition"]
    resources = ["*"] # RegisterTaskDefinition accepts no resource scope; the pass-role below is the real fence
  }
  statement {
    sid       = "PassOnlyTheTaskRoles"
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.task_execution.arn, aws_iam_role.heartbeat_task.arn]
  }

  # The migrate step's credential: READ exactly one secret - the DSN.
  # (THE Q8 SEAM again: what this secret CONTAINS decides what the migration
  # runs as; see infra/migrate.sh's role guard.)
  statement {
    sid       = "MigrateReadsTheDsn"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [aws_secretsmanager_secret.database_url.arn]
  }
}

resource "aws_iam_role_policy" "deploy" {
  name   = "deploy"
  role   = aws_iam_role.deploy.id
  policy = data.aws_iam_policy_document.deploy_permissions.json
}

# ── App Runner's two roles ───────────────────────────────────────────────────
data "aws_iam_policy_document" "apprunner_build_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["build.apprunner.amazonaws.com"]
    }
  }
}

# Pull access: how App Runner fetches the image from ECR.
resource "aws_iam_role" "apprunner_ecr_access" {
  name               = "spine-apprunner-ecr-access"
  assume_role_policy = data.aws_iam_policy_document.apprunner_build_trust.json
}

data "aws_iam_policy_document" "apprunner_ecr_pull" {
  statement {
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }
  statement {
    actions   = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:DescribeImages", "ecr:BatchCheckLayerAvailability"]
    resources = [aws_ecr_repository.spine.arn]
  }
}

resource "aws_iam_role_policy" "apprunner_ecr_access" {
  name   = "ecr-pull"
  role   = aws_iam_role.apprunner_ecr_access.id
  policy = data.aws_iam_policy_document.apprunner_ecr_pull.json
}

data "aws_iam_policy_document" "apprunner_instance_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["tasks.apprunner.amazonaws.com"]
    }
  }
}

# Instance role: what the RUNNING API may touch — the five named secrets,
# nothing else. (Its DB reach is network + the DSN, not IAM.)
resource "aws_iam_role" "apprunner_instance" {
  name               = "spine-apprunner-instance"
  assume_role_policy = data.aws_iam_policy_document.apprunner_instance_trust.json
}

data "aws_iam_policy_document" "read_the_five_secrets" {
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = values(local.spine_api_env_secrets)
  }
}

resource "aws_iam_role_policy" "apprunner_instance_secrets" {
  name   = "read-the-five-secrets"
  role   = aws_iam_role.apprunner_instance.id
  policy = data.aws_iam_policy_document.read_the_five_secrets.json
}

# ── ECS's two roles ──────────────────────────────────────────────────────────
data "aws_iam_policy_document" "ecs_tasks_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

# Execution role: what STARTS the task — image pull, log writes, secret
# injection at task start.
resource "aws_iam_role" "task_execution" {
  name               = "spine-task-execution"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_trust.json
}

data "aws_iam_policy_document" "task_execution" {
  statement {
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }
  statement {
    actions   = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:BatchCheckLayerAvailability"]
    resources = [aws_ecr_repository.spine.arn]
  }
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.heartbeat.arn}:*"]
  }
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = values(local.spine_worker_env_secrets)
  }
}

resource "aws_iam_role_policy" "task_execution" {
  name   = "start-the-heartbeat"
  role   = aws_iam_role.task_execution.id
  policy = data.aws_iam_policy_document.task_execution.json
}

# Task role: what the RUNNING worker may touch in AWS — nothing today. The
# beat speaks to the database (network + DSN) and, later, to the TSA the
# founder names over RFC-3161-HTTP (his §II.5; Q7's pair is PROPOSED in
# GATE_A_REVIEW_SHEET.md, wired NOWHERE) — neither is an AWS API. An empty
# role now beats a widened one later arriving without a diff.
resource "aws_iam_role" "heartbeat_task" {
  name               = "spine-heartbeat-task"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_trust.json
}
