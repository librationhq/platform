# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# Spec §A.2, the API clause: "App Runner (image, env-from-Secrets-Manager BY
# NAME, custom domain + managed TLS, health-check route)". One service — the
# single production runtime (D-008): this same process serves the console
# from its StaticFiles mount (packages/spine/api/app.py, mount_console —
# measured built).

resource "aws_apprunner_vpc_connector" "spine" {
  vpc_connector_name = "spine-rds"
  subnets            = [aws_subnet.private_a.id, aws_subnet.private_b.id]
  security_groups    = [aws_security_group.apprunner_connector.id]
}

resource "aws_apprunner_service" "api" {
  service_name = "spine-api"

  source_configuration {
    # NEVER SOURCE-CODE MODE: the ONE image (root Dockerfile, spec §A.1) —
    # what the API runs is byte-identical to what the workers run.
    image_repository {
      image_repository_type = "ECR"

      # IMPOSSIBLE-SHAPED ON PURPOSE: no image with this tag exists or will
      # ever be pushed (the repo is IMMUTABLE-tag, and the workflow tags by
      # commit sha). The landing hand seats the first real sha-tag in the
      # §IV-A act. Review text must not name a pullable artifact.
      image_identifier = "${aws_ecr_repository.spine.repository_url}:GATE-A-REVIEW-TEXT-NO-SUCH-IMAGE"

      image_configuration {
        port = "8000" # the Dockerfile's EXPOSE; web/vite.config.ts proxies it in dev

        # ENV FROM SECRETS MANAGER BY NAME (spec §A.2): the map's keys are
        # the exact env-var names the code reads; the values are the secret
        # resources' ARNs by reference. No value ever appears in text, in
        # the task definition, or in the image (§IV-A step 2's check).
        runtime_environment_secrets = local.spine_env_secrets
      }
    }

    # Deploys are PR-shaped acts through the manual-dispatch workflow only —
    # never ECR-push-triggered.
    auto_deployments_enabled = false

    authentication_configuration {
      access_role_arn = aws_iam_role.apprunner_ecr_access.arn
    }
  }

  instance_configuration {
    # Pilot-lean (C4-2): the smallest App Runner shape.
    cpu               = "0.25 vCPU"
    memory            = "0.5 GB"
    instance_role_arn = aws_iam_role.apprunner_instance.arn
  }

  health_check_configuration {
    protocol = "HTTP"
    # MEASURED, NOT PROPOSED: GET /healthz exists at tip
    # (packages/spine/api/app.py — "the health seam · the PUBLIC half
    # (DEPLOY_RUNBOOK §III.4)"), founder-ruled 2026-08-14, body byte-guarded
    # by packages/spine/tests/test_health_seam.py. The spec's §A.4
    # /healthz/runner PROPOSAL is superseded by this built, ruled surface —
    # flagged for him in GATE_A_REVIEW_SHEET.md.
    path                = "/healthz"
    healthy_threshold   = 2
    unhealthy_threshold = 3
    interval            = 10
    timeout             = 5
  }

  network_configuration {
    egress_configuration {
      egress_type       = "VPC"
      vpc_connector_arn = aws_apprunner_vpc_connector.spine.arn
    }
    ingress_configuration {
      is_publicly_accessible = true
    }
  }

  # As in infra/fargate.tf: the deploy workflow moves the image, not this text.
  lifecycle {
    ignore_changes = [source_configuration[0].image_repository[0].image_identifier]
  }
}

# ── Q6: the ruled names, both fronting the ONE service (D-008) ───────────────
# Managed TLS is what these associations ARE: App Runner issues + renews the
# cert once the validation records land — and those records, like all DNS,
# are his §II.1 hand. "Nothing registers until Gate A applies; the target is
# fixed" (D-116 Q6).
resource "aws_apprunner_custom_domain_association" "console" {
  domain_name = var.console_domain
  service_arn = aws_apprunner_service.api.arn
}

resource "aws_apprunner_custom_domain_association" "api" {
  domain_name = var.api_domain
  service_arn = aws_apprunner_service.api.arn
}
