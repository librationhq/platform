# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# D-006's WORM leg. Spec §A.2: "S3 Object-Lock bucket (retention window: a
# VARIABLE with no default — his word; WORM is a one-way door)". The window
# variable lives in infra/variables.tf with NO default; a plan cannot even be
# asked for without his number.

resource "aws_s3_bucket" "worm" {
  # The default name is DELIBERATELY AWS-INVALID (S3 refuses uppercase), so
  # this text cannot name a bucket anyone could claim or squat. The real
  # global name is set in the §IV-A act.
  bucket = var.worm_bucket_name

  # Object Lock can only be born, never bolted on — set at creation, forever.
  object_lock_enabled = true
}

resource "aws_s3_bucket_versioning" "worm" {
  bucket = aws_s3_bucket.worm.id
  versioning_configuration {
    status = "Enabled" # Object Lock requires versioning; suspending it is refused by AWS while lock is on
  }
}

resource "aws_s3_bucket_object_lock_configuration" "worm" {
  bucket = aws_s3_bucket.worm.id

  # Explicit ordering: AWS rejects Object Lock configuration if versioning is
  # not yet active on the bucket.
  depends_on = [aws_s3_bucket_versioning.worm]

  rule {
    default_retention {
      # COMPLIANCE, not GOVERNANCE — because GOVERNANCE is bypassable by a
      # permission (s3:BypassGovernanceRetention) and a WORM leg an
      # administrator can waive is not WORM. This mode choice is NAMED FOR
      # HIS EYE in GATE_A_REVIEW_SHEET.md beside his retention number:
      # together they are the one true one-way door (§IV-B), walked into
      # deliberately or not at all.
      mode = "COMPLIANCE"
      days = var.object_lock_retention_days # HIS WORD — no default exists
    }
  }
}

resource "aws_s3_bucket_public_access_block" "worm" {
  bucket = aws_s3_bucket.worm.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "worm" {
  bucket = aws_s3_bucket.worm.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms" # the account's default KMS key; no key ARN in text
    }
    bucket_key_enabled = true
  }
}

# Enforce TLS in transit on every request to the WORM bucket and its objects.
data "aws_iam_policy_document" "worm_tls_only" {
  statement {
    sid     = "DenyInsecureTransport"
    effect  = "Deny"
    actions = ["s3:*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    resources = [
      aws_s3_bucket.worm.arn,
      "${aws_s3_bucket.worm.arn}/*",
    ]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

resource "aws_s3_bucket_policy" "worm" {
  bucket = aws_s3_bucket.worm.id
  policy = data.aws_iam_policy_document.worm_tls_only.json
}
