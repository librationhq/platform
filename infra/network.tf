# ─────────────────────────────────────────────────────────────────────────────
# GATE A SCAFFOLD — REVIEWED TEXT, NOT AN ACT.
# Awaiting his §II items + his go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner
# in fix_plan.md, Q4). Structurally un-appliable: infra/gate.tf + infra/README.md.
# Spec: 1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md (vault abdadc5).
# ─────────────────────────────────────────────────────────────────────────────
#
# The smallest network that satisfies the runbook's sentence about the
# database (§III.2): "not publicly routable — reachable from the app services
# only", while keeping App Runner and Fargate outbound HTTPS alive. One VPC;
# two PRIVATE subnets (RDS demands a subnet group spanning two AZs even
# single-AZ; App Runner's VPC connector and the Fargate heartbeat task also
# run privately here); one PUBLIC subnet hosting ONLY the single-AZ NAT
# Gateway + Elastic IP (map_public_ip_on_launch = false).
#
# Why NAT is required at Gate A: aws_apprunner_service.api sets
# egress_type = "VPC" so it can reach private RDS, and AWS App Runner routes
# 100% of a VPC-egress service's outbound traffic (Fireworks LLM API, campus
# OIDC/JWKS, providers) through the VPC connector's subnets. Private subnets
# without a 0.0.0.0/0 -> NAT Gateway route blackhole all outbound HTTPS.
# Single-AZ NAT (~$32/mo) is the minimum working Gate A posture; multi-AZ NAT
# is the HA upgrade path when Gate B opens.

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
  tags   = { Name = "spine-igw" }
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
  map_public_ip_on_launch = false
  tags                    = { Name = "spine-public-a" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.spine.id
  tags   = { Name = "spine-public" }

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.spine.id
  }
}

resource "aws_route_table_association" "public_a" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public.id
}

resource "aws_eip" "nat" {
  domain = "vpc"
  tags   = { Name = "spine-nat-eip" }

  depends_on = [aws_internet_gateway.spine]
}

resource "aws_nat_gateway" "spine" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public_a.id
  tags          = { Name = "spine-nat-a" }

  depends_on = [aws_internet_gateway.spine]
}

# Private subnets route outbound internet traffic through the NAT Gateway so
# App Runner (egress_type = "VPC") and Fargate tasks reach external HTTPS APIs
# without public IPs or inbound internet reachability. RDS stays unreachable
# from the internet (publicly_accessible = false) and has zero egress rules.
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.spine.id
  tags   = { Name = "spine-private" }

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.spine.id
  }
}

resource "aws_route_table_association" "private_a" {
  subnet_id      = aws_subnet.private_a.id
  route_table_id = aws_route_table.private.id
}

resource "aws_route_table_association" "private_b" {
  subnet_id      = aws_subnet.private_b.id
  route_table_id = aws_route_table.private.id
}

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

# App Runner's VPC connector: egress only (routes VPC-local RDS traffic and
# outbound HTTPS via the private route table's NAT Gateway; public ingress is
# AWS-managed outside this VPC).
resource "aws_security_group" "apprunner_connector" {
  name        = "spine-apprunner-connector"
  description = "App Runner egress into the VPC (RDS + NAT outbound HTTPS)"
  vpc_id      = aws_vpc.spine.id

  egress {
    description = "all egress (RDS + NAT outbound HTTPS)"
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
