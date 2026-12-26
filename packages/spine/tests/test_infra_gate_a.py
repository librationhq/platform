"""Offline security & liveness regression tests for Gate A infra hardening.

Verifies the cured invariants from Proactive Sweep Part 3 ([P0-1a], [P0-1b],
[P1-5], [P1-6a], [P1-6b]) without touching AWS or Docker:
  - infra/network.tf + apprunner.tf + rds.tf + fargate.tf: non-overlapping VPC
    CIDRs, public subnet with map_public_ip_on_launch = false, IGW + EIP
    (domain = "vpc") + NAT Gateway (depends_on IGW), private route table
    0.0.0.0/0 -> NAT associated with private_a & private_b, private RDS with
    zero egress rules, private Fargate heartbeat with assign_public_ip = false.
  - infra/fargate.tf: cpu_architecture = "X86_64" matching deploy-gate-a.yml's
    linux/amd64 image build.
  - infra/iam.tf + secrets.tf: STS-valid OIDC sub binding (repo, ref,
    job_workflow_ref, event_name), MigrateReadsTheDsn bound ONLY to
    SPINE_MIGRATE_DATABASE_URL (never SPINE_DATABASE_URL, never in runtime
    spine_env_secrets), apprunner:ListServices present, ECS service actions
    scoped to heartbeat service ARN, EcsTaskDefinitionDescribe split from
    EcsTaskDefinitionRegister with ECS condition fences
    (ecs:compute-compatibility, ecs:task-cpu, ecs:task-memory, ecs:privileged),
    every iam:PassRole scoped by iam:PassedToService (ecs-tasks.amazonaws.com
    vs build.apprunner.amazonaws.com), and every Secrets Manager secret
    protected by aws_secretsmanager_secret_policy (block_public_policy = true,
    DenyInsecureTransport, plus explicit DenyRuntimeRoles on
    SPINE_MIGRATE_DATABASE_URL).
  - infra/s3_object_lock.tf: explicit depends_on versioning + bucket policy
    denying aws:SecureTransport = false on bucket and bucket/*.
  - infra/migrate.py: strict DSN validation + libpq PG* env translation so
    credentials never enter psql argv and flag injection fails closed.
"""
from __future__ import annotations

import importlib.util
import ipaddress
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
INFRA = ROOT / 'infra'


def _strip_hcl_comments(text: str) -> str:
    """Remove # and // line comments outside double-quoted HCL strings."""
    out = []
    for line in text.splitlines():
        in_str = False
        escaped = False
        i = 0
        while i < len(line):
            ch = line[i]
            if in_str:
                if escaped:
                    escaped = False
                elif ch == '\\':
                    escaped = True
                elif ch == '"':
                    in_str = False
                i += 1
            else:
                if ch == '"':
                    in_str = True
                    i += 1
                elif ch == '#' or line[i:i + 2] == '//':
                    break
                else:
                    i += 1
        out.append(line[:i])
    return '\n'.join(out)


def _extract_blocks(text: str, kind: str, block_type: str | None = None, name: str | None = None) -> list[str]:
    """Extract top-level or nested HCL blocks by header pattern using brace matching."""
    clean = _strip_hcl_comments(text)
    if block_type is not None and name is not None:
        header = re.compile(
            rf'\b{re.escape(kind)}\s+"{re.escape(block_type)}"\s+"{re.escape(name)}"\s*\{{'
        )
    elif block_type is not None:
        header = re.compile(rf'\b{re.escape(kind)}\s+"{re.escape(block_type)}"\s*\{{')
    else:
        header = re.compile(rf'\b{re.escape(kind)}\s*\{{')

    blocks: list[str] = []
    pos = 0
    while True:
        match = header.search(clean, pos)
        if not match:
            break
        start = match.end() - 1
        depth = 0
        in_str = False
        escaped = False
        i = start
        while i < len(clean):
            ch = clean[i]
            if in_str:
                if escaped:
                    escaped = False
                elif ch == '\\':
                    escaped = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        blocks.append(clean[match.start():i + 1])
                        pos = i + 1
                        break
            i += 1
        else:
            raise AssertionError(f'unterminated HCL block starting at {match.group(0)!r}')
    return blocks


def _single_block(path: Path, kind: str, block_type: str, name: str) -> str:
    blocks = _extract_blocks(path.read_text(encoding='utf-8'), kind, block_type, name)
    if len(blocks) != 1:
        raise AssertionError(f'expected 1 {kind} "{block_type}" "{name}" in {path.name}, found {len(blocks)}')
    return blocks[0]


def _extract_named_blocks(text: str, kind: str, block_type: str) -> dict[str, str]:
    """Extract all `<kind> "<block_type>" "<name>" { ... }` blocks keyed by name."""
    clean = _strip_hcl_comments(text)
    header = re.compile(rf'\b{re.escape(kind)}\s+"{re.escape(block_type)}"\s+"([^"]+)"\s*\{{')
    named: dict[str, str] = {}
    pos = 0
    while True:
        match = header.search(clean, pos)
        if not match:
            break
        block_name = match.group(1)
        start = match.end() - 1
        depth = 0
        in_str = False
        escaped = False
        i = start
        while i < len(clean):
            ch = clean[i]
            if in_str:
                if escaped:
                    escaped = False
                elif ch == '\\':
                    escaped = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        if block_name in named:
                            raise AssertionError(f'duplicate {kind} "{block_type}" "{block_name}"')
                        named[block_name] = clean[match.start():i + 1]
                        pos = i + 1
                        break
            i += 1
        else:
            raise AssertionError(f'unterminated HCL block starting at {match.group(0)!r}')
    return named


def _load_migrate_module():
    spec = importlib.util.spec_from_file_location('infra_migrate_under_test', INFRA / 'migrate.py')
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestGateANetworkAndEgress(unittest.TestCase):
    """[P0-1a]: App Runner VPC egress reaches external HTTPS via NAT without exposing RDS."""

    def test_vpc_and_subnet_cidrs_are_contained_and_disjoint(self):
        net_path = INFRA / 'network.tf'
        vpc_block = _single_block(net_path, 'resource', 'aws_vpc', 'spine')
        vpc_match = re.search(r'cidr_block\s*=\s*"([^"]+)"', vpc_block)
        self.assertIsNotNone(vpc_match)
        vpc_net = ipaddress.ip_network(vpc_match.group(1), strict=True)

        subnet_blocks = {
            name: _single_block(net_path, 'resource', 'aws_subnet', name)
            for name in ('private_a', 'private_b', 'public_a')
        }
        subnet_nets = {}
        for name, block in subnet_blocks.items():
            m = re.search(r'cidr_block\s*=\s*"([^"]+)"', block)
            self.assertIsNotNone(m, f'missing cidr_block in {name}')
            net = ipaddress.ip_network(m.group(1), strict=True)
            self.assertTrue(net.subnet_of(vpc_net), f'{name} ({net}) must lie inside VPC ({vpc_net})')
            subnet_nets[name] = net

        names = list(subnet_nets)
        for i, left in enumerate(names):
            for right in names[i + 1:]:
                self.assertFalse(
                    subnet_nets[left].overlaps(subnet_nets[right]),
                    f'{left} ({subnet_nets[left]}) overlaps {right} ({subnet_nets[right]})',
                )

        self.assertRegex(subnet_blocks['public_a'], r'map_public_ip_on_launch\s*=\s*false\b')

    def test_igw_eip_nat_and_route_tables_wire_private_egress(self):
        net_path = INFRA / 'network.tf'

        igw = _single_block(net_path, 'resource', 'aws_internet_gateway', 'spine')
        self.assertRegex(igw, r'vpc_id\s*=\s*aws_vpc\.spine\.id')

        pub_rt = _single_block(net_path, 'resource', 'aws_route_table', 'public')
        self.assertRegex(pub_rt, r'cidr_block\s*=\s*"0\.0\.0\.0/0"')
        self.assertRegex(pub_rt, r'gateway_id\s*=\s*aws_internet_gateway\.spine\.id')

        pub_assoc = _single_block(net_path, 'resource', 'aws_route_table_association', 'public_a')
        self.assertRegex(pub_assoc, r'subnet_id\s*=\s*aws_subnet\.public_a\.id')
        self.assertRegex(pub_assoc, r'route_table_id\s*=\s*aws_route_table\.public\.id')

        eip = _single_block(net_path, 'resource', 'aws_eip', 'nat')
        self.assertRegex(eip, r'domain\s*=\s*"vpc"')
        self.assertNotRegex(eip, r'\bvpc\s*=\s*true\b')
        self.assertRegex(eip, r'depends_on\s*=\s*\[\s*aws_internet_gateway\.spine\s*\]')

        nat = _single_block(net_path, 'resource', 'aws_nat_gateway', 'spine')
        self.assertRegex(nat, r'allocation_id\s*=\s*aws_eip\.nat\.id')
        self.assertRegex(nat, r'subnet_id\s*=\s*aws_subnet\.public_a\.id')
        self.assertRegex(nat, r'depends_on\s*=\s*\[\s*aws_internet_gateway\.spine\s*\]')

        priv_rt = _single_block(net_path, 'resource', 'aws_route_table', 'private')
        self.assertRegex(priv_rt, r'cidr_block\s*=\s*"0\.0\.0\.0/0"')
        self.assertRegex(priv_rt, r'nat_gateway_id\s*=\s*aws_nat_gateway\.spine\.id')

        for suffix in ('private_a', 'private_b'):
            assoc = _single_block(net_path, 'resource', 'aws_route_table_association', suffix)
            self.assertRegex(assoc, rf'subnet_id\s*=\s*aws_subnet\.{suffix}\.id')
            self.assertRegex(assoc, r'route_table_id\s*=\s*aws_route_table\.private\.id')

    def test_apprunner_rds_and_heartbeat_stay_private(self):
        connector = _single_block(INFRA / 'apprunner.tf', 'resource', 'aws_apprunner_vpc_connector', 'spine')
        self.assertIn('aws_subnet.private_a.id', connector)
        self.assertIn('aws_subnet.private_b.id', connector)
        self.assertNotIn('aws_subnet.public_a.id', connector)

        rds = _single_block(INFRA / 'rds.tf', 'resource', 'aws_db_instance', 'spine')
        self.assertRegex(rds, r'publicly_accessible\s*=\s*false\b')

        rds_sg = _single_block(INFRA / 'network.tf', 'resource', 'aws_security_group', 'rds')
        self.assertEqual(_extract_blocks(rds_sg, 'egress'), [])

        hb_svc = _single_block(INFRA / 'fargate.tf', 'resource', 'aws_ecs_service', 'heartbeat')
        self.assertIn('aws_subnet.private_a.id', hb_svc)
        self.assertIn('aws_subnet.private_b.id', hb_svc)
        self.assertNotIn('aws_subnet.public_a.id', hb_svc)
        self.assertRegex(hb_svc, r'assign_public_ip\s*=\s*false\b')


def _whole_infra() -> str:
    """Every line of infra/ that tofu would read, without comments. It refuses the forms the readers here cannot see."""
    unread = [p.name for p in INFRA.iterdir() if p.name.endswith(('.tofu', '.tf.json', '.tofu.json'))]
    if unread:
        raise AssertionError(f'tofu reads these files and this test does not: {unread}')
    text = _strip_hcl_comments('\n'.join(p.read_text(encoding='utf-8-sig') for p in sorted(INFRA.glob('*.tf'))))
    if re.search(r'(?m)^\s*module\b', text) or '/*' in re.sub(r'"(?:\\.|[^"\\\n])*"', '', text):
        raise AssertionError('a block comment or a module hides text from this test')
    if len(re.findall(r'(?m)^\s*resource\b', text)) != len(_resources(text)):
        raise AssertionError('write a resource as: resource "kind" "name" {')
    return text


def _resources(text: str) -> list[tuple[str, str]]:
    return re.findall(r'(?m)^\s*resource\s+"([^"]+)"\s+"([^"]+)"\s*\{', text)


def _lines(block: str, name: str) -> list[str]:
    """Every value that `name = value` has in this block."""
    return re.findall(rf'(?m)^\s*{name}\s*=\s*(\S.*?)\s*$', block)


class TestGateAKeepsItsPromises(unittest.TestCase):
    """Encryption, backups, the alarm, the log and the running image: a change made for another reason may not drop them.

    14 days, 90 days and 5 errors are build guesses, not ruled numbers (rds.tf, fargate.tf and cloudwatch.tf say so).
    If the founder sets another one, change it here in the same pull request."""

    def _one(self, kind: str, name: str) -> str:
        """The one block of this name in all of infra/, so that an override file cannot undo it."""
        blocks = _extract_blocks(_whole_infra(), 'resource', kind, name)
        self.assertEqual(len(blocks), 1, f'{kind}.{name}')
        for lifecycle in _extract_blocks(blocks[0], 'lifecycle'):
            self.assertNotRegex(lifecycle, r'\b(enabled|replace_triggered_by)\s*=',
                                f'{kind}.{name}: not made, or made again from this text')
        return blocks[0]

    def _is(self, block: str, name: str, value: str) -> None:
        self.assertEqual(_lines(block, name), [value], name)

    def _number(self, block: str, name: str) -> int:
        found = _lines(block, name)
        self.assertEqual(len(found), 1, name)
        self.assertRegex(found[0], r'^\d+$', f'{name} must be a plain number')
        return int(found[0])

    def test_the_database_is_encrypted_backed_up_and_hard_to_delete(self):
        rds = self._one('aws_db_instance', 'spine')
        self._is(rds, 'storage_encrypted', 'true')
        self.assertGreaterEqual(self._number(rds, 'backup_retention_period'), 14)
        self._is(rds, 'delete_automated_backups', 'false')
        self._is(rds, 'deletion_protection', 'true')
        self._is(rds, 'skip_final_snapshot', 'false')
        self._is(rds, 'manage_master_user_password', 'true')

    def test_the_server_error_alarm_can_fire_and_names_its_topic(self):
        alarm = self._one('aws_cloudwatch_metric_alarm', 'api_5xx')
        self._is(alarm, 'namespace', '"AWS/AppRunner"')
        self._is(alarm, 'metric_name', '"5xxStatusResponses"')
        self._is(alarm, 'statistic', '"Sum"')
        self._is(alarm, 'comparison_operator', '"GreaterThanOrEqualToThreshold"')
        self.assertLessEqual(self._number(alarm, 'threshold'), 5)
        self._is(alarm, 'period', '300')
        self._is(alarm, 'evaluation_periods', '1')  # with more, every period must be bad, one after the other
        self._is(alarm, 'ServiceName', 'aws_apprunner_service.api.service_name')
        self._is(alarm, 'ServiceID', 'aws_apprunner_service.api.service_id')
        self._is(alarm, 'alarm_actions', '[aws_sns_topic.alarms.arn]')
        self.assertIn(_lines(alarm, 'actions_enabled'), ([], ['true']))

    def test_the_beat_runs_and_its_log_is_kept(self):
        self._is(self._one('aws_ecs_service', 'heartbeat'), 'desired_count', '1')
        self.assertGreaterEqual(self._number(self._one('aws_cloudwatch_log_group', 'heartbeat'), 'retention_in_days'), 90)
        self._is(self._one('aws_ecs_task_definition', 'heartbeat'), 'awslogs-group',
                 'aws_cloudwatch_log_group.heartbeat.name')

    def test_an_apply_does_not_put_an_old_image_back(self):
        """deploy-gate-a.yml moves both images outside tofu; the text still names the first one."""
        for kind, name, kept in (
            ('aws_ecs_service', 'heartbeat', 'task_definition'),
            ('aws_apprunner_service', 'api', 'source_configuration[0].image_repository[0].image_identifier'),
        ):
            lifecycle = _extract_blocks(self._one(kind, name), 'lifecycle')
            self.assertEqual(len(lifecycle), 1, name)
            self._is(lifecycle[0], 'ignore_changes', f'[{kept}]')


class TestGateAStandingCost(unittest.TestCase):
    """What an environment pays for by the hour or the month, before anybody uses it, is this list and no more.

    Red here is a question, not a refusal: is the dearer text meant? If it is, change the list in the same pull request.
    There are no prices here: no test can see a provider change one."""

    #: Billed while it exists. Each with the lines that set its size.
    STANDING = {
        ('aws_nat_gateway', 'spine'): {},
        ('aws_eip', 'nat'): {},
        ('aws_db_instance', 'spine'): {
            'instance_class': '"db.t4g.small"', 'multi_az': 'false', 'allocated_storage': '20', 'storage_type': '"gp3"'},
        ('aws_ecs_service', 'heartbeat'): {'desired_count': '1', 'launch_type': '"FARGATE"'},
        ('aws_ecs_task_definition', 'heartbeat'): {'cpu': '"256"', 'memory': '"512"'},
        ('aws_apprunner_service', 'api'): {'cpu': '"0.25 vCPU"', 'memory': '"0.5 GB"'},
        ('aws_cloudwatch_metric_alarm', 'api_5xx'): {},
        **{('aws_secretsmanager_secret', name): {} for name in (
            'session_secret', 'fireworks_api_key', 'database_url', 'tenant_id', 'page_base_url', 'migrate_database_url')},
    }
    #: Kinds without a price of their own while nobody uses them.
    FREE = re.compile(
        r'aws_iam_\w+|aws_vpc|aws_subnet|aws_internet_gateway|aws_route_table|aws_route_table_association'
        r'|aws_security_group|aws_db_subnet_group|aws_apprunner_vpc_connector|aws_apprunner_custom_domain_association'
        r'|aws_ecs_cluster|aws_cloudwatch_log_group|aws_sns_topic|aws_sns_topic_subscription|aws_ecr_repository'
        r'|aws_s3_bucket|aws_s3_bucket_(versioning|object_lock_configuration|public_access_block|policy'
        r'|server_side_encryption_configuration)|aws_secretsmanager_secret_policy')
    #: Optional lines and blocks that add a standing price to an item above.
    PAID_OPTIONS = re.compile(
        r'\b(iops|storage_throughput|max_allocated_storage|additional_storage_volumes?|dedicated_log_volume'
        r'|performance_insights_\w+|database_insights_mode|monitoring_interval|ephemeral_storage'
        r'|managed_ebs_volume|replica(?="?\s*\{)'
        r'|auto_scaling_configuration_arn|secondary_\w+|containerInsights)\b')

    def test_no_new_larger_or_repeated_item_is_billed(self):
        text = _whole_infra()
        billed = [item for item in _resources(text) if not self.FREE.fullmatch(item[0])]
        self.assertEqual(sorted(billed), sorted(self.STANDING), 'a kind that is free while unused belongs in FREE')
        for (kind, name), sizes in self.STANDING.items():
            block = _extract_blocks(text, 'resource', kind, name)[0]
            self.assertNotRegex(block, r'(?m)^\s*(count|for_each)\s*=', f'{kind}.{name} is repeated')
            for line, value in sizes.items():
                self.assertEqual(_lines(block, line), [value], f'{kind}.{name}: {line}')
        self.assertEqual([m.group() for m in self.PAID_OPTIONS.finditer(text)], [], 'an option with a price of its own')


class TestThePinsSeeOrdinaryWaysOut(unittest.TestCase):
    """One edit each, which tofu accepts, that drops or adds something the two classes above name. A pin must turn red."""

    WAYS = {
        'the server-error alarm is not made (lifecycle enabled, OpenTofu 1.11 and later)': [
            ('cloudwatch.tf', r'(\n  ok_actions .*\n)', r'\1  lifecycle { enabled = false }\n')],
        'the alarm fires only after five bad minutes in a row': [
            ('cloudwatch.tf', r'(\n  period +=) 300\b', r'\1 60'), ('cloudwatch.tf', r'(\n  evaluation_periods +=) 1\b', r'\1 5')],
        'the worker writes no log': [
            ('fargate.tf', r'(?s)\n      logConfiguration = \{.*?\n      \}', '')],
        'a changed task replaces the service, which starts again from the first image': [
            ('fargate.tf', r'(\n    ignore_changes = \[task_definition\]\n)', r'\1    replace_triggered_by = [aws_ecs_task_definition.heartbeat]\n')],
        'no backups and no deletion protection: a comment opens after code': [
            ('rds.tf', r'(\n  publicly_accessible +=) false\n', r'\1 false /* later:\n'),
            ('rds.tf', r'(\n  deletion_protection +=) true\n', r'\1 true\n  */\n')],
        'a second gateway, in a file that starts with a byte order mark': [
            ('second.tf', '', '\ufeffresource "aws_nat_gateway" "b" {\n  subnet_id = aws_subnet.public_a.id\n}\n')],
        'the alarm names no service': [
            ('cloudwatch.tf', r'(?s)\n  dimensions = \{.*?\n  \}', '')],
        'a secret copied to a second region, billed as another secret': [
            ('secrets.tf', r'(resource "aws_secretsmanager_secret" "tenant_id" \{\n)', r'\1  replica {\n    region = "us-west-2"\n  }\n')],
        'a managed disk on the worker': [
            ('fargate.tf', r'(resource "aws_ecs_service" "heartbeat" \{\n)',
             r'\1  volume_configuration {\n    name = "x"\n    managed_ebs_volume {\n      size_in_gb = 500\n    }\n  }\n')],
    }

    def _every_pin_is_green(self, edits) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            infra = Path(tmp)
            for tf in INFRA.glob('*.tf'):
                (infra / tf.name).write_bytes(tf.read_bytes())
            for name, old, new in edits:
                path = infra / name
                text, found = re.subn(old, new, path.read_text(encoding='utf-8') if path.exists() else '')
                self.assertEqual(found, 1, f'{name} has changed: write this way again')
                path.write_text(text, encoding='utf-8')
            seen = unittest.TestResult()
            with mock.patch.dict(globals(), INFRA=infra):
                for pins in (TestGateAKeepsItsPromises, TestGateAStandingCost):
                    unittest.defaultTestLoader.loadTestsFromTestCase(pins).run(seen)
            self.assertEqual(seen.testsRun, 5)
            return seen.wasSuccessful()

    def test_each_way_turns_a_pin_red(self):
        self.assertTrue(self._every_pin_is_green([]), 'the text as it stands')
        for way, edits in self.WAYS.items():
            with self.subTest(way):
                self.assertFalse(self._every_pin_is_green(edits), 'every pin stays green')


class TestGateAFargateArchitecture(unittest.TestCase):
    """[P0-1b]: Fargate heartbeat matches deploy-gate-a.yml's single-arch linux/amd64 image."""

    def test_heartbeat_task_definition_pins_x86_64_linux(self):
        task_def = _single_block(INFRA / 'fargate.tf', 'resource', 'aws_ecs_task_definition', 'heartbeat')
        platforms = _extract_blocks(task_def, 'runtime_platform')
        self.assertEqual(len(platforms), 1)
        self.assertRegex(platforms[0], r'cpu_architecture\s*=\s*"X86_64"')
        self.assertRegex(platforms[0], r'operating_system_family\s*=\s*"LINUX"')
        self.assertNotIn('"ARM64"', task_def)


class TestGateAIamAndSecretsLeastPrivilege(unittest.TestCase):
    """[P1-5]: OIDC trust, separate migrate secret, App Runner list, scoped ECS & PassRole."""

    def test_oidc_deploy_trust_binds_workflow_and_dispatch_inside_sts_supported_sub(self):
        trust = _single_block(INFRA / 'iam.tf', 'data', 'aws_iam_policy_document', 'deploy_trust')
        conditions = _extract_blocks(trust, 'condition')
        self.assertEqual(len(conditions), 2)

        # AWS STS AssumeRoleWithWebIdentity only populates standard OIDC keys
        # (sub, aud, oaud, amr). Standalone :job_workflow_ref or :event_name
        # keys are unsupported and would always fail closed.
        self.assertNotIn('token.actions.githubusercontent.com:job_workflow_ref', trust)
        self.assertNotIn('token.actions.githubusercontent.com:event_name', trust)

        aud_cond = [c for c in conditions if 'token.actions.githubusercontent.com:aud' in c]
        sub_cond = [c for c in conditions if 'token.actions.githubusercontent.com:sub' in c]
        self.assertEqual(len(aud_cond), 1)
        self.assertEqual(len(sub_cond), 1)
        self.assertRegex(aud_cond[0], r'test\s*=\s*"StringEquals"')
        self.assertIn('"sts.amazonaws.com"', aud_cond[0])

        self.assertRegex(sub_cond[0], r'test\s*=\s*"StringEquals"')
        expected_sub = (
            'repo:${var.github_repository}:ref:refs/heads/main:'
            'job_workflow_ref:${var.github_repository}/.github/workflows/deploy-gate-a.yml@refs/heads/main:'
            'event_name:workflow_dispatch'
        )
        self.assertIn(f'"{expected_sub}"', sub_cond[0])

    def test_deploy_permissions_least_privilege_contract(self):
        deploy_doc = _single_block(INFRA / 'iam.tf', 'data', 'aws_iam_policy_document', 'deploy_permissions')
        stmts = _extract_blocks(deploy_doc, 'statement')
        by_sid: dict[str, str] = {}
        for stmt in stmts:
            m = re.search(r'sid\s*=\s*"([^"]+)"', stmt)
            self.assertIsNotNone(m, f'statement missing sid:\n{stmt}')
            by_sid[m.group(1)] = stmt

        # MigrateReadsTheDsn reads ONLY the migration-owner secret, NEVER the runtime app secret.
        migrate_stmt = by_sid['MigrateReadsTheDsn']
        self.assertIn('aws_secretsmanager_secret.migrate_database_url.arn', migrate_stmt)
        self.assertNotIn('aws_secretsmanager_secret.database_url.arn', migrate_stmt)
        self.assertNotIn('spine_env_secrets', migrate_stmt)

        # AppRunnerListServices present (requires "*") and AppRunnerDeploy scoped to api service ARN.
        list_stmt = by_sid['AppRunnerListServices']
        self.assertIn('"apprunner:ListServices"', list_stmt)
        self.assertRegex(list_stmt, r'resources\s*=\s*\[\s*"\*"\s*\]')

        ar_deploy = by_sid['AppRunnerDeploy']
        self.assertIn('"apprunner:UpdateService"', ar_deploy)
        self.assertIn('"apprunner:DescribeService"', ar_deploy)
        self.assertIn('aws_apprunner_service.api.arn', ar_deploy)
        self.assertNotIn('"*"', ar_deploy)

        # EcsDeploy scopes service mutations strictly to the heartbeat service ARN.
        ecs_deploy = by_sid['EcsDeploy']
        self.assertIn('"ecs:UpdateService"', ecs_deploy)
        self.assertIn('"ecs:DescribeServices"', ecs_deploy)
        self.assertIn('aws_ecs_service.heartbeat.arn', ecs_deploy)
        self.assertNotIn('"*"', ecs_deploy)

        # EcsTaskDefinitionDescribe: AWS ECS Service Authorization Reference
        # supports no resource-level ARN scoping for DescribeTaskDefinition.
        ecs_td_desc = by_sid['EcsTaskDefinitionDescribe']
        desc_actions = re.search(r'actions\s*=\s*\[([^\]]+)\]', ecs_td_desc, re.DOTALL)
        self.assertIsNotNone(desc_actions)
        self.assertEqual(set(re.findall(r'"([^"]+)"', desc_actions.group(1))), {'ecs:DescribeTaskDefinition'})
        self.assertRegex(ecs_td_desc, r'resources\s*=\s*\[\s*"\*"\s*\]')

        # EcsTaskDefinitionRegister: split onto its own statement with AWS ECS
        # condition keys pinned to infra/fargate.tf's heartbeat task definition.
        ecs_td_reg = by_sid['EcsTaskDefinitionRegister']
        reg_actions = re.search(r'actions\s*=\s*\[([^\]]+)\]', ecs_td_reg, re.DOTALL)
        self.assertIsNotNone(reg_actions)
        self.assertEqual(set(re.findall(r'"([^"]+)"', reg_actions.group(1))), {'ecs:RegisterTaskDefinition'})
        self.assertRegex(ecs_td_reg, r'resources\s*=\s*\[\s*"\*"\s*\]')

        hb_td = _single_block(INFRA / 'fargate.tf', 'resource', 'aws_ecs_task_definition', 'heartbeat')
        hb_cpu = re.search(r'\bcpu\s*=\s*"(\d+)"', hb_td)
        hb_mem = re.search(r'\bmemory\s*=\s*"(\d+)"', hb_td)
        self.assertIsNotNone(hb_cpu)
        self.assertIsNotNone(hb_mem)
        self.assertRegex(hb_td, r'requires_compatibilities\s*=\s*\[\s*"FARGATE"\s*\]')

        reg_conds = _extract_blocks(ecs_td_reg, 'condition')
        cond_by_key: dict[tuple[str, str], list[str]] = {}
        for cond in reg_conds:
            t_m = re.search(r'test\s*=\s*"([^"]+)"', cond)
            v_m = re.search(r'variable\s*=\s*"([^"]+)"', cond)
            vals_m = re.search(r'values\s*=\s*\[([^\]]+)\]', cond, re.DOTALL)
            self.assertIsNotNone(t_m, f'condition missing test:\n{cond}')
            self.assertIsNotNone(v_m, f'condition missing variable:\n{cond}')
            self.assertIsNotNone(vals_m, f'condition missing values:\n{cond}')
            key = (v_m.group(1), t_m.group(1))
            self.assertNotIn(key, cond_by_key, f'duplicate condition {key!r} in EcsTaskDefinitionRegister')
            cond_by_key[key] = re.findall(r'"([^"]+)"', vals_m.group(1))

        # AWS ECS Service Authorization Reference condition key types:
        # - ecs:compute-compatibility is ArrayOfString -> ForAllValues:StringEquals
        #   paired with Null = ["false"] so an empty/missing requiresCompatibilities
        #   list cannot bypass ForAllValues:StringEquals.
        # - ecs:task-cpu and ecs:task-memory are Numeric -> NumericEquals.
        # - ecs:privileged is String (not Bool) -> StringEqualsIfExists.
        self.assertEqual(
            cond_by_key,
            {
                ('ecs:compute-compatibility', 'ForAllValues:StringEquals'): ['FARGATE'],
                ('ecs:compute-compatibility', 'Null'): ['false'],
                ('ecs:task-cpu', 'NumericEquals'): [hb_cpu.group(1)],
                ('ecs:task-memory', 'NumericEquals'): [hb_mem.group(1)],
                ('ecs:privileged', 'StringEqualsIfExists'): ['false'],
            },
        )
        self.assertEqual(hb_cpu.group(1), '256')
        self.assertEqual(hb_mem.group(1), '512')

        # Across deploy_permissions, ONLY genuinely AWS-unscopable actions may use bare "*".
        wildcard_sids = {
            sid for sid, stmt in by_sid.items()
            if re.search(r'resources\s*=\s*\[[^\]]*"\*"', stmt)
        }
        self.assertEqual(
            wildcard_sids,
            {
                'EcrLogin',
                'AppRunnerListServices',
                'EcsTaskDefinitionDescribe',
                'EcsTaskDefinitionRegister',
            },
        )

        # Every iam:PassRole statement is strictly fenced by iam:PassedToService.
        pass_stmts = [s for s in stmts if '"iam:PassRole"' in s]
        self.assertEqual(len(pass_stmts), 2)
        for stmt in pass_stmts:
            self.assertIn('iam:PassedToService', stmt)

        ecs_pass = by_sid['PassOnlyTheTaskRoles']
        self.assertIn('aws_iam_role.task_execution.arn', ecs_pass)
        self.assertIn('aws_iam_role.heartbeat_task.arn', ecs_pass)
        self.assertIn('"ecs-tasks.amazonaws.com"', ecs_pass)
        self.assertNotIn('apprunner_ecr_access', ecs_pass)

        ar_pass = by_sid['PassOnlyTheAppRunnerEcrAccessRole']
        self.assertIn('aws_iam_role.apprunner_ecr_access.arn', ar_pass)
        self.assertIn('"apprunner.amazonaws.com"', ar_pass)
        self.assertIn('"build.apprunner.amazonaws.com"', ar_pass)
        self.assertNotIn('task_execution', ar_pass)
        self.assertNotIn('heartbeat_task', ar_pass)

        # App Runner build trust policy stays pinned strictly to build.apprunner.amazonaws.com.
        ar_trust = _single_block(INFRA / 'iam.tf', 'data', 'aws_iam_policy_document', 'apprunner_build_trust')
        self.assertIn('"build.apprunner.amazonaws.com"', ar_trust)
        self.assertNotIn('"apprunner.amazonaws.com"', ar_trust)

    def test_secrets_separation_and_zero_secret_values(self):
        secrets_text = _strip_hcl_comments((INFRA / 'secrets.tf').read_text(encoding='utf-8'))
        migrate_secret = _single_block(INFRA / 'secrets.tf', 'resource', 'aws_secretsmanager_secret', 'migrate_database_url')
        self.assertRegex(migrate_secret, r'name\s*=\s*"SPINE_MIGRATE_DATABASE_URL"')

        # Local runtime map must stay the exact 5 runtime secrets and NEVER include the owner DSN.
        map_match = re.search(r'spine_env_secrets\s*=\s*\{([^}]+)\}', secrets_text, re.DOTALL)
        self.assertIsNotNone(map_match)
        map_body = map_match.group(1)
        keys = re.findall(r'([A-Z0-9_]+)\s*=', map_body)
        self.assertEqual(
            keys,
            [
                'SPINE_SESSION_SECRET',
                'FIREWORKS_API_KEY',
                'SPINE_DATABASE_URL',
                'SPINE_TENANT_ID',
                'SPINE_PAGE_BASE_URL',
            ],
        )
        self.assertNotIn('SPINE_MIGRATE_DATABASE_URL', map_body)
        self.assertNotIn('migrate_database_url', map_body)

        # No secret version resource or literal 12-digit AWS account ARN anywhere in infra/*.tf.
        for tf_file in sorted(INFRA.glob('*.tf')):
            clean = _strip_hcl_comments(tf_file.read_text(encoding='utf-8'))
            self.assertNotIn('aws_secretsmanager_secret_version', clean, tf_file.name)
            self.assertNotRegex(clean, r'arn:aws:[a-z0-9-]+:[a-z0-9-]*:\d{12}:', tf_file.name)

    def _assert_deny_insecure_transport_statement(self, doc_block: str, doc_name: str):
        stmts = _extract_blocks(doc_block, 'statement')
        tls_stmts = [s for s in stmts if re.search(r'sid\s*=\s*"DenyInsecureTransport"', s)]
        self.assertEqual(len(tls_stmts), 1, f'{doc_name} must declare DenyInsecureTransport')
        stmt = tls_stmts[0]
        self.assertRegex(stmt, r'effect\s*=\s*"Deny"')
        self.assertRegex(stmt, r'actions\s*=\s*\[\s*"secretsmanager:\*"\s*\]')
        self.assertRegex(stmt, r'resources\s*=\s*\[\s*"\*"\s*\]')
        principals = _extract_blocks(stmt, 'principals')
        self.assertEqual(len(principals), 1, f'{doc_name} DenyInsecureTransport needs principals')
        self.assertRegex(principals[0], r'type\s*=\s*"\*"')
        self.assertRegex(principals[0], r'identifiers\s*=\s*\[\s*"\*"\s*\]')
        conds = _extract_blocks(stmt, 'condition')
        self.assertEqual(len(conds), 1, f'{doc_name} DenyInsecureTransport needs aws:SecureTransport condition')
        self.assertRegex(conds[0], r'test\s*=\s*"Bool"')
        self.assertRegex(conds[0], r'variable\s*=\s*"aws:SecureTransport"')
        self.assertRegex(conds[0], r'values\s*=\s*\[\s*"false"\s*\]')

    def test_every_secret_has_tls_only_policy_and_migrate_denies_runtime_roles(self):
        secrets_raw = (INFRA / 'secrets.tf').read_text(encoding='utf-8')
        secrets_clean = _strip_hcl_comments(secrets_raw)
        iam_raw = (INFRA / 'iam.tf').read_text(encoding='utf-8')

        secrets = _extract_named_blocks(secrets_raw, 'resource', 'aws_secretsmanager_secret')
        self.assertEqual(
            set(secrets),
            {
                'session_secret',
                'fireworks_api_key',
                'database_url',
                'tenant_id',
                'page_base_url',
                'migrate_database_url',
            },
        )

        policies = _extract_named_blocks(secrets_raw, 'resource', 'aws_secretsmanager_secret_policy')
        self.assertTrue(policies, 'infra/secrets.tf must attach aws_secretsmanager_secret_policy to every secret')

        # Collect the secret references inside local.spine_env_secrets for for_each resolution.
        map_match = re.search(r'spine_env_secrets\s*=\s*\{([^}]+)\}', secrets_clean, re.DOTALL)
        self.assertIsNotNone(map_match)
        runtime_secret_names = set(
            re.findall(r'aws_secretsmanager_secret\.([a-z0-9_]+)\.arn', map_match.group(1))
        )

        covered_secrets: set[str] = set()
        for pol_name, pol_block in policies.items():
            self.assertRegex(
                pol_block,
                r'block_public_policy\s*=\s*true\b',
                f'aws_secretsmanager_secret_policy.{pol_name} must set block_public_policy = true',
            )
            doc_match = re.search(r'policy\s*=\s*data\.aws_iam_policy_document\.([a-z0-9_]+)\.json\b', pol_block)
            self.assertIsNotNone(
                doc_match,
                f'aws_secretsmanager_secret_policy.{pol_name} must reference a data.aws_iam_policy_document',
            )
            doc_name = doc_match.group(1)
            doc_block = _single_block(INFRA / 'secrets.tf', 'data', 'aws_iam_policy_document', doc_name)
            self._assert_deny_insecure_transport_statement(doc_block, doc_name)
            # Resource policies on these secrets must be strictly Deny-only (never widen access via Allow).
            for stmt in _extract_blocks(doc_block, 'statement'):
                self.assertRegex(stmt, r'effect\s*=\s*"Deny"', f'{doc_name} must only contain Deny statements')

            direct = re.search(r'secret_arn\s*=\s*aws_secretsmanager_secret\.([a-z0-9_]+)\.arn\b', pol_block)
            if direct:
                covered_secrets.add(direct.group(1))
            elif (
                re.search(r'for_each\s*=\s*local\.spine_env_secrets\b', pol_block)
                and re.search(r'secret_arn\s*=\s*each\.value\b', pol_block)
            ):
                covered_secrets.update(runtime_secret_names)
            else:
                self.fail(
                    f'aws_secretsmanager_secret_policy.{pol_name} must bind secret_arn directly '
                    'or via for_each = local.spine_env_secrets / each.value'
                )

        self.assertEqual(
            covered_secrets,
            set(secrets),
            f'uncovered secrets without aws_secretsmanager_secret_policy: {sorted(set(secrets) - covered_secrets)}',
        )

        # Schema-owner SPINE_MIGRATE_DATABASE_URL must have its own dedicated policy
        # explicitly denying every non-deploy IAM role declared in infra/iam.tf.
        migrate_pol = _single_block(
            INFRA / 'secrets.tf', 'resource', 'aws_secretsmanager_secret_policy', 'migrate_database_url'
        )
        self.assertRegex(migrate_pol, r'secret_arn\s*=\s*aws_secretsmanager_secret\.migrate_database_url\.arn\b')
        self.assertRegex(migrate_pol, r'block_public_policy\s*=\s*true\b')
        migrate_doc_match = re.search(
            r'policy\s*=\s*data\.aws_iam_policy_document\.([a-z0-9_]+)\.json\b', migrate_pol
        )
        self.assertIsNotNone(migrate_doc_match)
        migrate_doc = _single_block(
            INFRA / 'secrets.tf', 'data', 'aws_iam_policy_document', migrate_doc_match.group(1)
        )
        self._assert_deny_insecure_transport_statement(migrate_doc, migrate_doc_match.group(1))

        stmts = _extract_blocks(migrate_doc, 'statement')
        deny_roles_stmts = [s for s in stmts if re.search(r'sid\s*=\s*"DenyRuntimeRoles"', s)]
        self.assertEqual(len(deny_roles_stmts), 1, 'migrate_database_url policy must declare DenyRuntimeRoles')
        deny_stmt = deny_roles_stmts[0]
        self.assertRegex(deny_stmt, r'effect\s*=\s*"Deny"')
        self.assertRegex(deny_stmt, r'actions\s*=\s*\[\s*"secretsmanager:\*"\s*\]')
        self.assertRegex(deny_stmt, r'resources\s*=\s*\[\s*"\*"\s*\]')
        principals = _extract_blocks(deny_stmt, 'principals')
        self.assertEqual(len(principals), 1)
        self.assertRegex(principals[0], r'type\s*=\s*"\*"')
        self.assertRegex(principals[0], r'identifiers\s*=\s*\[\s*"\*"\s*\]')

        conds = _extract_blocks(deny_stmt, 'condition')
        self.assertEqual(len(conds), 1)
        self.assertRegex(conds[0], r'test\s*=\s*"ArnEquals"')
        self.assertRegex(conds[0], r'variable\s*=\s*"aws:PrincipalArn"')

        all_iam_roles = set(_extract_named_blocks(iam_raw, 'resource', 'aws_iam_role'))
        non_deploy_roles = all_iam_roles - {'deploy'}
        self.assertGreaterEqual(
            non_deploy_roles,
            {'apprunner_instance', 'task_execution', 'heartbeat_task', 'apprunner_ecr_access'},
        )
        denied_role_refs = set(re.findall(r'aws_iam_role\.([a-z0-9_]+)\.arn', conds[0]))
        self.assertEqual(denied_role_refs, non_deploy_roles)
        self.assertNotIn('aws_iam_role.deploy.arn', deny_stmt)


class TestGateAS3WormHardening(unittest.TestCase):
    """[P1-6a]: S3 WORM bucket enforces TLS-only transport and explicit versioning ordering."""

    def test_object_lock_depends_on_versioning(self):
        lock_cfg = _single_block(
            INFRA / 's3_object_lock.tf', 'resource', 'aws_s3_bucket_object_lock_configuration', 'worm'
        )
        self.assertRegex(lock_cfg, r'depends_on\s*=\s*\[\s*aws_s3_bucket_versioning\.worm\s*\]')

    def test_bucket_policy_denies_insecure_transport(self):
        s3_path = INFRA / 's3_object_lock.tf'
        policy = _single_block(s3_path, 'resource', 'aws_s3_bucket_policy', 'worm')
        self.assertRegex(policy, r'bucket\s*=\s*aws_s3_bucket\.worm\.id')
        self.assertRegex(policy, r'policy\s*=\s*data\.aws_iam_policy_document\.worm_tls_only\.json')

        doc = _single_block(s3_path, 'data', 'aws_iam_policy_document', 'worm_tls_only')
        stmts = _extract_blocks(doc, 'statement')
        self.assertEqual(len(stmts), 1)
        stmt = stmts[0]
        self.assertRegex(stmt, r'effect\s*=\s*"Deny"')
        self.assertRegex(stmt, r'actions\s*=\s*\[\s*"s3:\*"\s*\]')
        self.assertIn('aws_s3_bucket.worm.arn', stmt)
        self.assertIn('"${aws_s3_bucket.worm.arn}/*"', stmt)
        self.assertRegex(stmt, r'test\s*=\s*"Bool"')
        self.assertRegex(stmt, r'variable\s*=\s*"aws:SecureTransport"')
        self.assertRegex(stmt, r'values\s*=\s*\[\s*"false"\s*\]')


class TestGateAGatePreserved(unittest.TestCase):
    """Gate A scaffold remains structurally un-appliable."""

    def test_gate_tf_validation_intact(self):
        gate_text = _strip_hcl_comments((INFRA / 'gate.tf').read_text(encoding='utf-8'))
        self.assertRegex(gate_text, r'condition\s*=\s*var\.gate_a_go\s*!=\s*var\.gate_a_go')


class TestMigrateSafePsqlEnv(unittest.TestCase):
    """[P1-6b]: infra/migrate.py rejects flag injection and never passes DSN in psql argv."""

    @classmethod
    def setUpClass(cls):
        cls.migrate = _load_migrate_module()

    def test_dsn_env_parses_uris_and_conninfo(self):
        env = self.migrate.dsn_env(
            'postgresql://spine_owner:s%40cr%3At%2Fp@rds.example.edu:5432/spine'
            '?sslmode=verify-full&application_name=release-1'
        )
        self.assertEqual(
            env,
            {
                'PGUSER': 'spine_owner',
                'PGPASSWORD': 's@cr:t/p',
                'PGHOST': 'rds.example.edu',
                'PGPORT': '5432',
                'PGDATABASE': 'spine',
                'PGSSLMODE': 'verify-full',
                'PGAPPNAME': 'release-1',
            },
        )

        unix_env = self.migrate.dsn_env('postgres://postgres@/spine?application_name=local_run')
        self.assertEqual(
            unix_env,
            {'PGUSER': 'postgres', 'PGDATABASE': 'spine', 'PGAPPNAME': 'local_run'},
        )
        self.assertNotIn('PGHOST', unix_env)

        ipv6_env = self.migrate.dsn_env('postgresql://owner@[::1]:5432/spine')
        self.assertEqual(ipv6_env, {'PGUSER': 'owner', 'PGHOST': '::1', 'PGPORT': '5432', 'PGDATABASE': 'spine'})

        ipv6_zone_env = self.migrate.dsn_env('postgresql://owner@[fe80::1%25eth0]:5432/spine')
        self.assertEqual(
            ipv6_zone_env,
            {'PGUSER': 'owner', 'PGHOST': 'fe80::1%eth0', 'PGPORT': '5432', 'PGDATABASE': 'spine'},
        )

        multi_env = self.migrate.dsn_env('postgresql://owner@h1.example.edu:5432,h2.example.edu:5433/spine')
        self.assertEqual(
            multi_env,
            {'PGUSER': 'owner', 'PGHOST': 'h1.example.edu,h2.example.edu', 'PGPORT': '5432,5433', 'PGDATABASE': 'spine'},
        )

        # [P1-1] Multi-host IPv6 + bracketed password characters in userinfo.
        multi_v6 = self.migrate.dsn_env('postgresql://owner@h1.example.edu:5432,[::1]:5433/spine')
        self.assertEqual(
            multi_v6,
            {'PGUSER': 'owner', 'PGHOST': 'h1.example.edu,::1', 'PGPORT': '5432,5433', 'PGDATABASE': 'spine'},
        )
        bracket_pw = self.migrate.dsn_env('postgresql://owner:p[topsecret]@rds.example.edu/spine')
        self.assertEqual(
            bracket_pw,
            {'PGUSER': 'owner', 'PGPASSWORD': 'p[topsecret]', 'PGHOST': 'rds.example.edu', 'PGDATABASE': 'spine'},
        )

        # [P1-3] RFC 3986 query decoding preserves literal '+' verbatim (never unquote_plus).
        plus_env = self.migrate.dsn_env(
            'postgresql://owner@rds.example.edu/spine'
            '?password=a+b%2Bc&application_name=rel+1%20gate&options=-c%20timezone%3DUTC+5'
        )
        self.assertEqual(
            plus_env,
            {
                'PGUSER': 'owner',
                'PGHOST': 'rds.example.edu',
                'PGDATABASE': 'spine',
                'PGPASSWORD': 'a+b+c',
                'PGAPPNAME': 'rel+1 gate',
                'PGOPTIONS': '-c timezone=UTC+5',
            },
        )

        # Valid ?host= (Unix socket dir + multi-host) and conninfo IPv6 zone host.
        self.assertEqual(
            self.migrate.dsn_env('postgresql://owner@/spine?host=/run/postgresql'),
            {'PGUSER': 'owner', 'PGDATABASE': 'spine', 'PGHOST': '/run/postgresql'},
        )
        self.assertEqual(
            self.migrate.dsn_env('postgresql://owner@/spine?host=h1.example.edu,h2.example.edu'),
            {'PGUSER': 'owner', 'PGDATABASE': 'spine', 'PGHOST': 'h1.example.edu,h2.example.edu'},
        )
        self.assertEqual(
            self.migrate.dsn_env('host=fe80::1%eth0 dbname=spine'),
            {'PGHOST': 'fe80::1%eth0', 'PGDATABASE': 'spine'},
        )
        # Percent-encoded Unix domain socket in URI authority remains supported.
        self.assertEqual(
            self.migrate.dsn_env('postgresql://owner@%2Fvar%2Frun%2Fpostgresql/spine'),
            {'PGUSER': 'owner', 'PGHOST': '/var/run/postgresql', 'PGDATABASE': 'spine'},
        )

        kv_env = self.migrate.dsn_env(
            "host=rds.example.edu hostaddr=192.0.2.10 port=5432 user=owner password='p w\\'\\\\x' dbname=spine sslmode=verify-full"
        )
        self.assertEqual(
            kv_env,
            {
                'PGHOST': 'rds.example.edu',
                'PGHOSTADDR': '192.0.2.10',
                'PGPORT': '5432',
                'PGUSER': 'owner',
                'PGPASSWORD': "p w'\\x",
                'PGDATABASE': 'spine',
                'PGSSLMODE': 'verify-full',
            },
        )
        addr_v6 = self.migrate.dsn_env('hostaddr=fe80::1%eth0 dbname=spine')
        self.assertEqual(addr_v6, {'PGHOSTADDR': 'fe80::1%eth0', 'PGDATABASE': 'spine'})

    def test_dsn_env_rejects_flag_injection_and_malformed_inputs_without_leaking_secret(self):
        bad_dsns = [
            '-c SELECT 1',
            '--command=SELECT 1',
            '-f /etc/passwd',
            '-X',
            '',
            '   ',
            ' postgresql://owner:topsecret@h/d',
            'postgresql://owner:topsecret@h/d ',
            'spine_db_bare_name',
            'postgresql://',
            'postgresql://@',
            'postgresql://:@',
            'postgresql://owner@',
            'postgresql://,/spine',
            'postgresql://h1.example.edu,/spine',
            'postgresql://,h1.example.edu/spine',
            'postgresql://h1.example.edu,,h2.example.edu/spine',
            'host=',
            'dbname=',
            "dbname='   '",
            "host=rds.example.edu dbname='   '",
            'hostaddr=,',
            'hostaddr=,,, port=5432,5433,5434,5435',
            'hostaddr=127.0.0.1, dbname=spine',
            'hostaddr=not-an-ip dbname=spine',
            'host=h1.example.edu,h2.example.edu hostaddr=127.0.0.1 dbname=spine',
            'host=h1.example.edu hostaddr=127.0.0.1,192.0.2.1 dbname=spine',
            'postgresql://[user:topsecret]/db',
            'postgresql://owner:topsecret@[]/db',
            'postgresql://owner:topsecret@[::1%eth0]/spine',
            'postgresql://owner:topsecret@[::1%25]/spine',
            'postgresql://owner:topsecret@[::1%25%2Cevil.example.edu]/spine',
            'postgresql://owner:topsecret@h1.example.edu%2Cevil.example.edu/spine',
            'postgresql://owner:topsecret@rds.example.edu evil/spine',
            'postgresql://owner:topsecret@rds.example.edu%20evil/spine',
            'postgresql://owner:topsecret@h1.example.edu:5432:6432/db',
            'postgresql://owner:topsecret@rds.example.edu:notaport/spine?port=5432',
            'postgresql://owner:topsecret@rds.example.edu:5432%2C6432/spine',
            'postgresql://owner:topsecret@rds.example.edu:/spine',
            'postgresql://owner:topsecret@[::1]:/spine',
            'postgresql://owner:topsecret@rds.example.edu/spine?port=,,,',
            'postgresql://owner:topsecret@rds.example.edu/spine?port=5432,6432',
            'postgresql://owner:topsecret@rds.example.edu:' + ('9' * 5000) + '/spine',
            'postgresql://owner:topsecret@rds.example.edu/spine?port=' + ('9' * 5000),
            'postgresql://owner:topsecret%ff@rds.example.edu/spine',
            'postgresql://owner:topsecret%2G@rds.example.edu/spine',
            'postgresql://owner:topsecret%2@rds.example.edu/spine',
            'postgresql://owner:topsecret%@rds.example.edu/spine',
            'postgresql://owner:topsecret@rds.example.edu/spine?application_name=bad%ff',
            # [P2-2] Lone surrogates rejected upfront across URI and conninfo.
            'postgresql://owner:topsecret\udcff@rds.example.edu/spine',
            'host=rds.example.edu dbname=spine\ud800',
            # [P1-1] Duplicate/colliding keys and immediate validation before overwrites.
            'postgresql://owner@rds.example.edu/spine?password=topsecret&password=other',
            'postgresql://owner@rds.example.edu/spine?sslmode=verify-full&sslmode=disable',
            'postgresql://owner@rds.example.edu/spine?port=5432&port=5432',
            'postgresql://owner:topsecret%00@rds.example.edu/spine?password=clean',
            'postgresql://owner@rds.example.edu/spine?host=evil.example.edu',
            'postgresql://owner@rds.example.edu/spine?dbname=other',
            'postgresql://owner:topsecret@rds.example.edu/spine?user=other',
            'postgresql://owner:topsecret@rds.example.edu/spine?password=other',
            'postgresql://owner@rds.example.edu:5432/spine?port=5433',
            'postgresql://owner@:5432,h2.example.edu:5433/spine',
            'postgresql://owner@rds.example.edu/%20%20%20?dbname=spine',
            'host=rds.example.edu port=notaport port=5432 dbname=spine',
            'host=rds.example.edu password=topsecret password=other dbname=spine',
            'host=rds.example.edu password=topsecret\x00 password=clean dbname=spine',
            # [P1-2] Strict RFC 3986 '@' and '=' matching PG18 libpq 180000.
            'postgresql://user@evil.example.edu@rds.example.edu/spine',
            'postgresql://owner:p@ss@rds.example.edu/spine',
            'postgresql://owner@rds.example.edu/spine?options=-c%20search_path=evil',
            'postgresql://owner@rds.example.edu/spine?sslmode=verify-full;dbname=other',
            'postgresql://owner@rds.example.edu/spine?password=a=b=c',
            # [P2-3] Strict ?host=, conninfo host=, and percent-decoded URI authority host validation.
            'postgresql://owner@%5B%3A%3A1%5D/spine',
            'postgresql://owner@h%5B1%5D.example.edu/spine',
            'postgresql://owner@rds%3Aexample.edu/spine',
            'postgresql://owner@rds%25example.edu/spine',
            'postgresql://owner@/spine?host=h1.example.edu%2Cevil.example.edu',
            'postgresql://owner@/spine?host=::1%25%2Cevil.example.edu',
            'postgresql://owner@/spine?host=',
            'postgresql://owner@/spine?host=rds.example.edu:5432',
            'postgresql://owner@/spine?host=[::1]',
            'host=fe80::1%bad!zone dbname=spine',
            'host=rds.example.edu:5432 dbname=spine',
            'host=[::1] dbname=spine',
            'postgresql://owner:topsecret@h/d#',
            'postgresql://owner:topsecret@h/d#fragment',
            'postgresql://owner:topsecret@h/d?sslmode',
            'postgresql://owner:topsecret@h/d?sslmode=require&',
            'postgresql://owner:topsecret@h/d?sslmode=require&&application_name=a',
            'postgresql://owner:topsecret@h/d\n',
            'postgresql://owner:topsecret@h/d\x1b',
            'postgresql://owner:topsecret@h/d\x7f',
            'postgresql://owner:topsecret%0a@h/d',
            'postgresql://owner:topsecret%00@h/d',
            'postgresql://owner:topsecret%1b@h/d',
            'postgresql://owner:topsecret%7f@h/d',
            'postgresql://owner:topsecret%09@h/d',
            'postgresql://owner:topsecret@h:0/d',
            'postgresql://owner:topsecret@h:70000/d',
            'postgresql://owner:topsecret@h:notaport/d',
            'postgresql://owner:topsecret@h/d?unknown_opt=topsecret_val',
            'postgresql://owner@h/d?topsecret_key=val',
            'topsecretBase64Token==',
            "host=h password='topsecret",
            'host=h trailing_garbage',
            'host=h password=topsecret\\',
            'host=h bad_key=topsecret_val',
            'host=h topsecret_key=val',
            'host=h password=abc\x1bdef',
        ]
        for bad in bad_dsns:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as ctx:
                    self.migrate.dsn_env(bad)
                msg = str(ctx.exception)
                self.assertNotIn('topsecret', msg)
                self.assertNotIn('topsecret_key', msg)
                self.assertNotIn('topsecretBase64Token', msg)
                self.assertNotIn('SELECT 1', msg)

    def test_main_execs_psql_without_dsn_in_argv_and_clears_stale_pg_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            mig_dir = Path(tmp)
            (mig_dir / '0001_fixture.sql').write_text(
                "BEGIN;\nSELECT 1;\nINSERT INTO spine.schema_migrations (version, file_sha256) "
                f"VALUES ('0001', '{self.migrate.PLACEHOLDER}');\nCOMMIT;\n",
                encoding='utf-8',
            )
            secret_dsn = 'postgresql://owner:super_secret_pw@rds.example.edu:5432/spine?sslmode=verify-full'
            captured: dict[str, object] = {}

            def fake_execvp(file, args):
                captured['file'] = file
                captured['args'] = list(args)
                captured['env'] = dict(os.environ)
                raise RuntimeError('execvp_intercepted')

            env = {
                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                'SPINE_MIGRATE_DATABASE_URL': secret_dsn,
                'PGHOST': 'stale.other.example.edu',
                'PGDATABASE': 'stale_other_db',
                'PGCLIENTENCODING': 'LATIN1',
                'PGSSLROOTCERT': '/etc/ssl/rds-ca.pem',
            }
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                mock.patch.object(os, 'execvp', side_effect=fake_execvp),
                mock.patch.object(os, 'dup2'),
            ):
                with self.assertRaisesRegex(RuntimeError, 'execvp_intercepted'):
                    self.migrate.main()

            self.assertEqual(captured['file'], 'psql')
            self.assertEqual(
                captured['args'],
                ['psql', '-X', '-w', '-v', 'ON_ERROR_STOP=1', '-qtA', '-f', '-'],
            )
            self.assertFalse(any('super_secret_pw' in a or 'rds.example.edu' in a for a in captured['args']))
            child_env = captured['env']
            self.assertNotIn('SPINE_MIGRATE_DATABASE_URL', child_env)
            self.assertEqual(child_env['PGUSER'], 'owner')
            self.assertEqual(child_env['PGPASSWORD'], 'super_secret_pw')
            self.assertEqual(child_env['PGHOST'], 'rds.example.edu')
            self.assertEqual(child_env['PGPORT'], '5432')
            self.assertEqual(child_env['PGDATABASE'], 'spine')
            self.assertEqual(child_env['PGSSLMODE'], 'verify-full')
            self.assertEqual(child_env['PGCLIENTENCODING'], 'UTF8')
            self.assertEqual(child_env['PGSSLROOTCERT'], '/etc/ssl/rds-ca.pem')

    def test_main_scrubs_all_ambient_pg_vars_and_preserves_only_strict_tls(self):
        with tempfile.TemporaryDirectory() as tmp:
            mig_dir = Path(tmp)
            (mig_dir / '0001_fixture.sql').write_text(
                "BEGIN;\nSELECT 1;\nINSERT INTO spine.schema_migrations (version, file_sha256) "
                f"VALUES ('0001', '{self.migrate.PLACEHOLDER}');\nCOMMIT;\n",
                encoding='utf-8',
            )
            dsn_no_ssl = 'postgresql://owner:super_secret_pw@rds.example.edu:5432/spine'

            def run_with_env(env):
                captured: dict[str, object] = {}

                def fake_execvp(file, args):
                    captured['env'] = dict(os.environ)
                    raise RuntimeError('execvp_intercepted')

                with (
                    mock.patch.dict(os.environ, env, clear=True),
                    mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                    mock.patch.object(os, 'execvp', side_effect=fake_execvp),
                    mock.patch.object(os, 'dup2'),
                ):
                    with self.assertRaisesRegex(RuntimeError, 'execvp_intercepted'):
                        self.migrate.main()
                return captured['env']

            # Strictly TLS-strengthening ambient vars survive when DSN omits them;
            # every other ambient PG* var is scrubbed fail-closed.
            scrubbed_vars = {
                'PGPASSFILE': '/tmp/evil.pgpass',
                'PGSERVICEFILE': '/tmp/evil.pg_service.conf',
                'PGSYSCONFDIR': '/tmp/evil-pgconf',
                'PGSSLMAXPROTOCOLVERSION': 'TLSv1.0',
                'PGSSLCERT': '/tmp/evil.crt',
                'PGSSLKEY': '/tmp/evil.key',
                'PGSSLCRL': '/tmp/evil.crl',
                'PGSSLCRLDIR': '/tmp/evil-crldir',
                'PGSSLSNI': '0',
                'PGSSLCOMPRESSION': '1',
                'PGREQUIREPEER': 'evil',
                'PGKRBSRVNAME': 'evil',
                'PGGSSLIB': 'evil',
                'PGGSSDELEGATION': '1',
                'PGSERVICE': 'evil_svc',
                'PGOPTIONS': '-c search_path=evil',
                'PGHOSTADDR': '192.0.2.1',
                'PGAPPNAME': 'evil_app',
                'PGCLIENTENCODING': 'LATIN1',
                'PGCUSTOM_UNKNOWN': 'evil',
            }
            strict_tls = {
                'PGSSLMODE': 'verify-full',
                'PGSSLROOTCERT': '/etc/ssl/rds-ca.pem',
                'PGCHANNELBINDING': 'require',
                'PGREQUIREAUTH': 'scram-sha-256,gss',
                'PGSSLMINPROTOCOLVERSION': 'TLSv1.3',
            }
            child_env = run_with_env({
                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                'SPINE_MIGRATE_DATABASE_URL': dsn_no_ssl,
                **scrubbed_vars,
                **strict_tls,
            })
            for k, v in strict_tls.items():
                self.assertEqual(child_env.get(k), v, f'expected strict ambient TLS var {k} preserved')
            for k in scrubbed_vars:
                if k == 'PGCLIENTENCODING':
                    self.assertEqual(child_env[k], 'UTF8')
                else:
                    self.assertNotIn(k, child_env, f'expected ambient {k} scrubbed')

            # Weak ambient sslmode / channel_binding / TLS version / require_auth
            # (downgrade risk) MUST be scrubbed.
            for weak_mode, weak_tls, weak_auth in (
                ('disable', 'TLSv1', 'none'),
                ('allow', 'TLSv1.1', 'password'),
                ('prefer', 'TLSv1.1', 'md5'),
                ('prefer', 'TLSv1', '!scram-sha-256'),
                ('prefer', 'TLSv1.1', 'scram-sha-256,md5'),
                ('prefer', 'TLSv1.1', 'oauth'),
            ):
                with self.subTest(weak_sslmode=weak_mode, weak_tls=weak_tls, weak_auth=weak_auth):
                    weak_env = run_with_env({
                        'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                        'SPINE_MIGRATE_DATABASE_URL': dsn_no_ssl,
                        'PGSSLMODE': weak_mode,
                        'PGCHANNELBINDING': 'disable',
                        'PGSSLMINPROTOCOLVERSION': weak_tls,
                        'PGREQUIREAUTH': weak_auth,
                        'PGPASSFILE': '/tmp/evil.pgpass',
                    })
                    self.assertNotIn('PGSSLMODE', weak_env)
                    self.assertNotIn('PGCHANNELBINDING', weak_env)
                    self.assertNotIn('PGSSLMINPROTOCOLVERSION', weak_env)
                    self.assertNotIn('PGREQUIREAUTH', weak_env)
                    self.assertNotIn('PGPASSFILE', weak_env)

            # [P1-3] + [P2-1] Malformed/unrecognized ambient TLS settings MUST fail closed before execvp.
            bad_ambient_cases = [
                {'PGSSLMODE': 'VERIFY-FULL'},
                {'PGSSLMODE': 'verify_full'},
                {'PGSSLMODE': ' verify-full'},
                {'PGCHANNELBINDING': 'REQUIRE'},
                {'PGCHANNELBINDING': 'invalid'},
                {'PGSSLMINPROTOCOLVERSION': 'tlsv1.3'},
                {'PGSSLMINPROTOCOLVERSION': 'TLSv2.0'},
                {'PGREQUIREAUTH': 'SCRAM-SHA-256'},
                {'PGREQUIREAUTH': 'scram-sha-256,'},
                {'PGREQUIREAUTH': ',scram-sha-256'},
                {'PGREQUIREAUTH': 'scram-sha-256,,gss'},
                {'PGREQUIREAUTH': 'scram-sha-256, gss'},
                {'PGREQUIREAUTH': '!unknown'},
                {'PGREQUIREAUTH': 'scram-sha-256,!md5'},
                {'PGREQUIREAUTH': '!scram-sha-256,md5'},
                {'PGREQUIREAUTH': 'scram-sha-256,scram-sha-256'},
                {'PGREQUIREAUTH': '!none,!none'},
                {'PGREQUIREAUTH': 'scram-sha-256,!scram-sha-256'},
                {'PGSSLROOTCERT': '   '},
                {'PGSSLROOTCERT': '/etc/ssl/ca.pem\n'},
                {'PGSSLROOTCERT': '/etc/ssl/ca.pem\x1b'},
                {'PGSSLROOTCERT': '/etc/ssl/ca\udcff.pem'},
            ]
            for bad_ambient in bad_ambient_cases:
                with self.subTest(bad_ambient=bad_ambient):
                    with (
                        mock.patch.dict(
                            os.environ,
                            {
                                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                                'SPINE_MIGRATE_DATABASE_URL': dsn_no_ssl,
                                **bad_ambient,
                            },
                            clear=True,
                        ),
                        mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                        mock.patch.object(os, 'execvp') as mock_exec,
                    ):
                        with self.assertRaises(ValueError):
                            self.migrate.main()
                        mock_exec.assert_not_called()

            # CLI __main__ refusal on invalid ambient PGREQUIREAUTH exits 1 with
            # empty stdout, static REFUSED stderr, and zero value echo.
            cli_res = subprocess.run(
                [sys.executable, '-I', '-B', str(INFRA / 'migrate.py'), str(mig_dir)],
                env={
                    'PATH': os.environ.get('PATH', os.defpath),
                    'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                    'SPINE_MIGRATE_DATABASE_URL': dsn_no_ssl,
                    'PGREQUIREAUTH': 'scram-sha-256,!md5',
                },
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(cli_res.returncode, 1)
            self.assertEqual(cli_res.stdout, '')
            self.assertTrue(cli_res.stderr.startswith('migrate: REFUSED: '), cli_res.stderr)
            self.assertNotIn('scram-sha-256', cli_res.stderr)
            self.assertNotIn('!md5', cli_res.stderr)
            self.assertNotIn('super_secret_pw', cli_res.stderr)
            self.assertNotIn('Traceback', cli_res.stderr)

    def test_main_refuses_flag_injection_before_execvp(self):
        with tempfile.TemporaryDirectory() as tmp:
            mig_dir = Path(tmp)
            (mig_dir / '0001_fixture.sql').write_text(
                "BEGIN;\nSELECT 1;\nINSERT INTO spine.schema_migrations (version, file_sha256) "
                f"VALUES ('0001', '{self.migrate.PLACEHOLDER}');\nCOMMIT;\n",
                encoding='utf-8',
            )
            env = {
                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                'SPINE_MIGRATE_DATABASE_URL': '-c SELECT 1',
            }
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                mock.patch.object(os, 'execvp') as mock_exec,
            ):
                with self.assertRaises(ValueError):
                    self.migrate.main()
                mock_exec.assert_not_called()


if __name__ == '__main__':
    unittest.main()
