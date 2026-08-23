# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# Spec §A.2, the database clause: "RDS PG18 db.t4g.small single-AZ 20GB gp3,
# KMS at-rest, backups + PITR, not publicly routable". Every attribute below
# is that sentence and nothing else.

resource "aws_db_subnet_group" "spine" {
  name       = "spine"
  subnet_ids = [aws_subnet.private_a.id, aws_subnet.private_b.id]
}

resource "aws_db_instance" "spine" {
  identifier     = "spine"
  engine         = "postgres"
  engine_version = "18" # PG18 — the harness's own scratch engine (db/apply_harness.py: postgres:18-alpine)
  instance_class = "db.t4g.small"

  # single-AZ at Gate A; the T1 dial is "single-AZ → Multi-AZ
  # (modify-and-reboot)" (DEPLOY_RUNBOOK §IV-C) — a dial, not a re-platform.
  multi_az = false

  allocated_storage = 20
  storage_type      = "gp3"

  # "KMS default at-rest": encrypted with the account's default RDS KMS key —
  # no kms_key_id named, so no key ARN can appear in review text.
  storage_encrypted = true

  db_name  = "spine"
  username = "spine_master"
  # The master credential is NEVER in this text: RDS mints and custodies it
  # in Secrets Manager (DEPLOY_RUNBOOK §II.3, SPINE_DATABASE_URL row: "the
  # master credential is minted by his hand (or RDS-managed rotation) and
  # lives only in Secrets Manager").
  manage_master_user_password = true

  db_subnet_group_name   = aws_db_subnet_group.spine.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false

  # "backups + PITR": automated backups retained 14 days; PITR is what
  # automated backups on RDS mean. **14 IS A BUILD GUESS, not a ruled
  # number** — reversible with a modify; nothing is lost AT GATE A (fictional
  # data, §IV-B), though LOWERING it later discards recovery points older than
  # the new window, which is a Gate B consequence this text outlives. His to
  # set at the §IV-A sitting (contrast `object_lock_retention_days`, which
  # deliberately has NO default because WORM is a one-way door).
  backup_retention_period  = 14
  delete_automated_backups = false
  deletion_protection      = true

  # Gate A carries fictional data only ("fictional data is disposable by
  # design; that is what Gate A is FOR" — §IV-B), but deletion still goes
  # through a deliberate two-step (flip protection, then destroy), never a
  # single command.
  skip_final_snapshot       = false
  final_snapshot_identifier = "spine-final"

  # ── THE Q8 SEAM, NAMED WHERE IT ENTERS (D-116 Q8) ──────────────────────────
  # "The app connects as a NOBYPASSRLS role; RLS becomes a real second belt"
  # — a DOORED ARC THAT LANDS BEFORE ANY APPLY. This text therefore does NOT
  # treat the master/superuser connection posture as permanent:
  #   · the app role (NOBYPASSRLS, not the table owner — §IV-A step 3) is
  #     CREATED by that arc's migration, not by tofu;
  #   · its NAME enters config inside the SPINE_DATABASE_URL secret VALUE
  #     (his hand, §II.3) — see infra/secrets.tf, the SPINE_DATABASE_URL
  #     block, and infra/migrate.sh's role guard;
  #   · nothing here may grow a convenience that assumes the master role is
  #     what the services connect as.
}
