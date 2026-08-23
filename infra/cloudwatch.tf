# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# Spec §A.2: "CloudWatch alarms → SNS (the ntfy bridge as a stub with its
# TODO named)". Sized to §IV-A step 9's floor — "Page on harm-risk, never on
# CPU" — and no further: one topic, the 5xx/health alarm the runbook names.

resource "aws_sns_topic" "alarms" {
  name = "spine-gate-a-alarms"
}

# ── THE NTFY BRIDGE — A STUB, ITS TODO NAMED (spec §A.2's own words) ─────────
# TODO(§IV-A step 9, his hand): SNS → the founder's ntfy P0 channel. The
# constitution's push channel is ntfy (3_Engineering.md v1.18: "The founder
# P0 push channel is WIRED (ntfy; ⚠ pre-vested until his device confirms)").
# His topic name/URL is HIS — it never appears in repo text, so no
# aws_sns_topic_subscription can be written here without inventing it. The
# landing shape when he provides it is one resource:
#
#   resource "aws_sns_topic_subscription" "ntfy" {
#     topic_arn = aws_sns_topic.alarms.arn
#     protocol  = "https"
#     endpoint  = <his ntfy endpoint - his hand, never review text>
#   }
#
# Until then: alarms land on the topic and the topic has no subscriber —
# stated here rather than discovered during an incident.

# The runbook's "CloudWatch 5xx/health alarm" (§IV-A step 9), on the API.
resource "aws_cloudwatch_metric_alarm" "api_5xx" {
  alarm_name          = "spine-api-5xx"
  alarm_description   = "App Runner is answering with server errors - harm-risk page, not a CPU page (ARCHITECTURE 8.1 / E13.2 posture)."
  namespace           = "AWS/AppRunner"
  metric_name         = "5xxStatusResponses"
  statistic           = "Sum"
  # **THESE THREE ARE BUILD GUESSES, not ruled numbers** — 5 server errors
  # in one 5-minute window, alarming on the first breach. Chosen to fire on
  # a real fault rather than a lone blip; every one is a reversible modify,
  # and the right values are the ones his first week of real traffic shows.
  period              = 300
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"

  dimensions = {
    ServiceName = aws_apprunner_service.api.service_name
    ServiceID   = aws_apprunner_service.api.service_id
  }

  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
}

# NAMED OPEN, NOT BUILT: §IV-A step 9's "one staleness alarm on
# `last_beat_at`" (A38 — "the whole heartbeat monitor, zero new code") reads
# a DATABASE value, so it needs an emitted metric or a scheduled probe that
# only exists once something runs. It is deploy-hour work, listed in
# GATE_A_REVIEW_SHEET.md's OPEN table — writing a fake alarm on a metric
# nothing emits would be a dead needle dressed as monitoring.
