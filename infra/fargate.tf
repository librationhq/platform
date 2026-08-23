# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# Spec §A.2, the worker clause: "Fargate heartbeat (0.25 vCPU/0.5GB ARM, same
# image, outbound-only)". SAME image, different argv — the Dockerfile's own
# header names the command: `python3 -m packages.spine.worker`.
#
# ponytail: the intake worker gets NO task definition here. §IV-A step 6 says
# "start it, or record its deferral with the reason (council: deferrable at
# fictional-pilot volume)" — when its hour comes it is this same task
# definition with the argv `python3 -m packages.spine.intake.worker`, one
# more block, added under review at that hour.

resource "aws_ecs_cluster" "spine" {
  name = "spine"
}

resource "aws_cloudwatch_log_group" "heartbeat" {
  name              = "/ecs/spine-heartbeat"
  # **90 IS A BUILD GUESS, not a ruled number** — reversible modify, but it
  # carries a real recurring cost against the ~$57–65/mo pilot floor, and an
  # audit posture may want longer. His at the §IV-A sitting.
  retention_in_days = 90
}

resource "aws_ecs_task_definition" "heartbeat" {
  family                   = "spine-heartbeat"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = "256" # 0.25 vCPU
  memory                   = "512" # 0.5 GB

  runtime_platform {
    cpu_architecture        = "ARM64"
    operating_system_family = "LINUX"
  }

  execution_role_arn = aws_iam_role.task_execution.arn
  task_role_arn      = aws_iam_role.heartbeat_task.arn

  container_definitions = jsonencode([
    {
      name = "heartbeat"

      # The SAME impossible-shaped review-text tag as App Runner's — one
      # image, one digest, the landing hand seats the first real sha-tag in
      # the §IV-A act (see infra/apprunner.tf for the shape's law).
      image = "${aws_ecr_repository.spine.repository_url}:GATE-A-REVIEW-TEXT-NO-SUCH-IMAGE"

      # Only the command differs (spec §A.1) — the beat, whose SIGTERM-clean
      # exit between organs is §IV-A step 5's own check.
      command = ["python3", "-m", "packages.spine.worker"]

      essential = true

      # The identical five-name env contract, from Secrets Manager by
      # reference (infra/secrets.tf): what the API reads is what the worker
      # reads.
      secrets = [
        for env_name, secret_arn in local.spine_env_secrets : {
          name      = env_name
          valueFrom = secret_arn
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.heartbeat.name
          awslogs-region        = var.aws_region
          awslogs-stream-prefix = "beat"
        }
      }
    }
  ])
}

resource "aws_ecs_service" "heartbeat" {
  name            = "spine-heartbeat"
  cluster         = aws_ecs_cluster.spine.id
  task_definition = aws_ecs_task_definition.heartbeat.arn
  desired_count   = 1
  launch_type     = "FARGATE"

  network_configuration {
    # Public subnet + public IP is the NAT-less egress path (the ~$32/mo
    # refusal, infra/network.tf); OUTBOUND-ONLY is enforced by the SG's zero
    # ingress rules, not by placement.
    subnets          = [aws_subnet.public_a.id]
    security_groups  = [aws_security_group.heartbeat.id]
    assign_public_ip = true
  }
}
