# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────

variable "aws_region" {
  description = "The region word is ALREADY HIS: DEPLOY_RUNBOOK §II.4 — 'C4-2 names us-east-2. His word seals it before the first resource is created.'"
  type        = string
  default     = "us-east-2"

  validation {
    condition     = var.aws_region == "us-east-2"
    error_message = "us-east-2 is the ruled region (DEPLOY_RUNBOOK §II.4, C4-2). Changing it is a founder ruling, not a variable."
  }
}

# ── THE ONE-WAY DOOR: HIS NUMBER, NEVER A DEFAULT ────────────────────────────
# Spec §A.2, verbatim: "S3 Object-Lock bucket (retention window: a VARIABLE
# with no default — his word; WORM is a one-way door)". Any plan that reaches
# this variable without his number stops here — a second, independent blocker
# behind infra/gate.tf.
variable "object_lock_retention_days" {
  description = "HIS WORD (DEPLOY_RUNBOOK §III.2: 'retention window chosen deliberately — WORM is the one true one-way door'). No default, by spec."
  type        = number
  # NO default — structural, not an omission.
}

variable "worm_bucket_name" {
  description = "Global S3 name for the WORM bucket. The default is DELIBERATELY AWS-INVALID (uppercase is refused by S3), so review text cannot name a claimable bucket; the landing hand sets the real name in the §IV-A act."
  type        = string
  default     = "GATE-A-REVIEW-TEXT-NOT-A-BUCKET"
}

variable "github_repository" {
  description = "The org/repo the OIDC trust condition binds to. Default per the repo's own enforcement root: evals/check_pins.py seals repo-keyed to `librationhq/platform`."
  type        = string
  default     = "librationhq/platform"
}

# ── Q6 — THE RULED NAMES (targets fixed; NOTHING registers now) ──────────────
# The D-116 banner, Q6, whole: "· **Q6 · DNS — *\"console.libration.ai\"***
# (the API beside it at `api.libration.ai`, per the option he selected).
# Nothing registers until Gate A applies; the target is fixed."
# D-008 is one production runtime, so both names front the SAME App Runner
# service; DNS records + cert validation are his §II.1 hands, never this text.
variable "console_domain" {
  description = "Ruled target (D-116 Q6). Registered by nothing until Gate A applies."
  type        = string
  default     = "console.libration.ai"
}

variable "api_domain" {
  description = "Ruled target (D-116 Q6): 'the API beside it'. Same single runtime (D-008)."
  type        = string
  default     = "api.libration.ai"
}
