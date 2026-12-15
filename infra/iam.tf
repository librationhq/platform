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

    # Only THIS repo, ONLY main, ONLY deploy-gate-a.yml, ONLY workflow_dispatch.
    # AWS STS AssumeRoleWithWebIdentity only exposes standard OIDC claims
    # (sub, aud, oaud, amr) as IAM condition keys — standalone keys such as
    # token.actions.githubusercontent.com:job_workflow_ref or :event_name are
    # not populated by STS and would always deny. Binding job_workflow_ref and
    # event_name inside the customized GitHub OIDC `sub` claim fails closed
    # against every other workflow/trigger on main and works natively in STS
    # once the §IV-A hand runs the one-time repository OIDC sub customization:
    #   gh api -X PUT /repos/librationhq/platform/actions/oidc/customization/sub \
    #     -F use_default=false \
    #     -f 'include_claim_keys[]=repo' -f 'include_claim_keys[]=ref' \
    #     -f 'include_claim_keys[]=job_workflow_ref' -f 'include_claim_keys[]=event_name'
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values = [
        "repo:${var.github_repository}:ref:refs/heads/main:job_workflow_ref:${var.github_repository}/.github/workflows/deploy-gate-a.yml@refs/heads/main:event_name:workflow_dispatch",
      ]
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
    sid       = "AppRunnerListServices"
    actions   = ["apprunner:ListServices"]
    resources = ["*"] # AWS App Runner ListServices does not support resource-level ARN scoping
  }
  statement {
    sid       = "AppRunnerDeploy"
    actions   = ["apprunner:UpdateService", "apprunner:DescribeService", "apprunner:ListOperations"]
    resources = [aws_apprunner_service.api.arn]
  }
  statement {
    sid       = "EcsDeploy"
    actions   = ["ecs:UpdateService", "ecs:DescribeServices"]
    resources = [aws_ecs_service.heartbeat.arn]
  }
  statement {
    sid       = "EcsTaskDefinitionDescribe"
    actions   = ["ecs:DescribeTaskDefinition"]
    resources = ["*"] # AWS ECS Service Authorization Reference supports no resource-level ARN scoping for DescribeTaskDefinition
  }
  statement {
    sid       = "EcsTaskDefinitionRegister"
    actions   = ["ecs:RegisterTaskDefinition"]
    resources = ["*"] # AWS ECS Developer Guide uses "*" for RegisterTaskDefinition; fenced by ECS condition keys below + iam:PassRole

    # ecs:compute-compatibility is an ArrayOfString context key; pair
    # ForAllValues:StringEquals with Null = false so an empty/missing
    # requiresCompatibilities list cannot bypass the set operator.
    condition {
      test     = "ForAllValues:StringEquals"
      variable = "ecs:compute-compatibility"
      values   = ["FARGATE"]
    }

    condition {
      test     = "Null"
      variable = "ecs:compute-compatibility"
      values   = ["false"]
    }

    condition {
      test     = "NumericEquals"
      variable = "ecs:task-cpu"
      values   = ["256"]
    }

    condition {
      test     = "NumericEquals"
      variable = "ecs:task-memory"
      values   = ["512"]
    }

    # ecs:privileged is a String-typed AWS ECS condition key (not Bool).
    condition {
      test     = "StringEqualsIfExists"
      variable = "ecs:privileged"
      values   = ["false"]
    }
  }
  statement {
    sid       = "PassOnlyTheTaskRoles"
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.task_execution.arn, aws_iam_role.heartbeat_task.arn]

    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["ecs-tasks.amazonaws.com"]
    }
  }
  statement {
    sid       = "PassOnlyTheAppRunnerEcrAccessRole"
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.apprunner_ecr_access.arn]

    # App Runner's UpdateService control plane evaluates iam:PassedToService
    # against apprunner.amazonaws.com while the role's trust policy remains
    # pinned to build.apprunner.amazonaws.com.
    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["apprunner.amazonaws.com", "build.apprunner.amazonaws.com"]
    }
  }

  # The migrate step's credential: READ only the separate schema-owner secret
  # (SPINE_MIGRATE_DATABASE_URL), never the runtime app secret SPINE_DATABASE_URL
  # (THE Q8 SEAM; see infra/migrate.sh's role guard).
  statement {
    sid       = "MigrateReadsTheDsn"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [aws_secretsmanager_secret.migrate_database_url.arn]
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
    resources = values(local.spine_env_secrets)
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
    resources = values(local.spine_env_secrets)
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
