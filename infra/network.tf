# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# The smallest network that satisfies the runbook's sentence about the
# database (§III.2): "not publicly routable — reachable from the app services
# only". One VPC; two PRIVATE subnets (RDS demands a subnet group spanning
# two AZs even single-AZ); one PUBLIC subnet for the outbound-only Fargate
# task.
#
# ponytail: no NAT gateway, deliberately — ~$32/mo against C4-2's ruled
# ~$57–65/mo pilot floor. The heartbeat task instead runs in the public
# subnet with a public IP and a security group that allows NOTHING inbound
# (outbound-only is enforced by the SG, not by private placement). Upgrade
# path when the budget word changes: private subnet + NAT, one edit here.

resource "aws_vpc" "spine" {
  # **`10.61.0.0/16` IS A BUILD GUESS, not a ruled number** — any RFC-1918
  # block with room for the subnets below serves; picked to avoid the
  # 10.0/172.17 ranges Docker and default VPCs squat on. Changing it is a
  # REPLACE of the VPC, so it is the one guess here worth his eye BEFORE
  # §IV-A step 1 rather than after.
  cidr_block           = "10.61.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "spine-gate-a" }
}

resource "aws_internet_gateway" "spine" {
  vpc_id = aws_vpc.spine.id
}

# Two AZ letters, never full AZ names hardcoded: suffixing the ruled region
# keeps this file free of copy-paste identifiers.
resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.spine.id
  cidr_block        = "10.61.1.0/24"
  availability_zone = "${var.aws_region}a"
  tags              = { Name = "spine-private-a" }
}

resource "aws_subnet" "private_b" {
  vpc_id            = aws_vpc.spine.id
  cidr_block        = "10.61.2.0/24"
  availability_zone = "${var.aws_region}b"
  tags              = { Name = "spine-private-b" }
}

resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.spine.id
  cidr_block              = "10.61.10.0/24"
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = true
  tags                    = { Name = "spine-public-a" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.spine.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.spine.id
  }
}

resource "aws_route_table_association" "public_a" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public.id
}

# The private subnets keep the VPC's default (local-only) route table: no
# route out, none needed — the database talks to nobody it did not answer.

# ── security groups: who may speak to whom, exhaustively ────────────────────

# The database: inbound 5432 from the two app SGs and NOTHING else. No
# egress rule is granted beyond the VPC-local default reply path.
resource "aws_security_group" "rds" {
  name        = "spine-rds"
  description = "RDS: 5432 from app services only (DEPLOY_RUNBOOK III.2)"
  vpc_id      = aws_vpc.spine.id

  ingress {
    description     = "postgres from App Runner VPC connector"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.apprunner_connector.id]
  }

  ingress {
    description     = "postgres from the heartbeat task"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.heartbeat.id]
  }
}

# App Runner's VPC connector: egress only (it exists so the API can reach
# RDS; the public side of App Runner is AWS-managed and not in this VPC).
resource "aws_security_group" "apprunner_connector" {
  name        = "spine-apprunner-connector"
  description = "App Runner egress into the VPC (RDS only)"
  vpc_id      = aws_vpc.spine.id

  egress {
    description = "all egress (RDS + AWS endpoints)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# The heartbeat task: OUTBOUND-ONLY is this block — zero ingress rules.
# (Spec §A.2: "Fargate heartbeat (… outbound-only)".)
resource "aws_security_group" "heartbeat" {
  name        = "spine-heartbeat"
  description = "Heartbeat worker: no inbound, outbound only (spec A.2)"
  vpc_id      = aws_vpc.spine.id

  egress {
    description = "all egress (RDS, ECR pulls, Secrets Manager, TSA later)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
