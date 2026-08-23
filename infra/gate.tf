# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). THIS FILE IS THE STRUCTURAL GATE ITSELF.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# THE GATE, IN ONE SENTENCE: this variable has no default and NO VALUE ON
# EARTH passes its validation, so `tofu plan` and `tofu apply` fail by
# construction — on every machine, with every flag, with any credential.
#
#   · `tofu plan -input=false` (CI's shape) dies first: "No value for
#     required variable".
#   · `tofu plan -var gate_a_go=anything` — or TF_VAR_gate_a_go, or a
#     tfvars file — dies at the validation below, which rejects every value
#     including the one you just tried.
#   · `tofu validate` is untouched (validations bind values, and validate
#     binds none) — so the syntax witness the spec's §B names stays honest.
#
# WHO OPENS IT, AND HOW: the landing hand DELETES this validation block —
# never works around it — in the §IV-A act itself, after his §II items are
# done, this text is reviewed, and he has spoken the go word (D-116 Q4:
# "Apply stays gated on his §II + secrets + the go word"). Deleting it any
# earlier is the exact act this file exists to make visible in a diff.
#
# A door instructed to `tofu apply` this tree MUST fail here. That failure
# is the passing result.

variable "gate_a_go" {
  description = "REVIEW TEXT GATE — no value opens this; see the header above."
  type        = string
  # No default: even asking for a plan demands a value…

  validation {
    # …and every value is refused. `var != var` is false for every string,
    # written this way because the expression must reference the variable.
    condition     = var.gate_a_go != var.gate_a_go
    error_message = "GATE A SCAFFOLD IS REVIEWED TEXT, NOT AN ACT. No -var, env var, or tfvars value opens this gate. It opens only when the landing hand deletes this validation block in the §IV-A act — after his §II items, the review, and his go word (DEPLOY_RUNBOOK §IV-A; D-116 Q4)."
  }
}
