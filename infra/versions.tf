# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────

terraform {
  # UNVERIFIED-BY-WIRE: no tofu binary exists on the build machine (measured;
  # spec §B's honest branch). The landing hand re-measures both pins at first
  # `tofu init`. OpenTofu resolves `hashicorp/aws` from its own registry.
  required_version = ">= 1.8.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # NO BACKEND BLOCK — DELIBERATE (spec §B: "no backend, … local state").
  # Where state lives for a real apply is decided beside his §II items and
  # recorded before §IV-A step 1; review text configures no state home, so
  # nothing anywhere remembers an apply that must not happen.
}

provider "aws" {
  region = var.aws_region

  # NO credentials, NO profile, NO assume_role are configured here or anywhere
  # in this tree, and none exist in the repo or CI (spec §B: "No provider
  # credentials exist in the repo or CI (OIDC role unset ⇒ plans only)").
  # Even with infra/gate.tf removed, a plan on a clean machine dies here.

  default_tags {
    tags = {
      Project = "libration-spine"
      Gate    = "A"
      Managed = "opentofu"
    }
  }
}
