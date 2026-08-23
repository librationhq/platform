# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────

resource "aws_ecr_repository" "spine" {
  name = "spine"

  # IMMUTABLE, because rollback law depends on it — DEPLOY_RUNBOOK §IV-B:
  # "tags are immutable so 'previous' is a fact, not a guess."
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

# The one output this tree owes the deploy workflow's text; everything else
# is referenced by resource, never by copied string.
output "ecr_repository_url" {
  value       = aws_ecr_repository.spine.repository_url
  description = "Where the ONE image (the root Dockerfile, spec A.1) is pushed by the OIDC-only workflow."
}
