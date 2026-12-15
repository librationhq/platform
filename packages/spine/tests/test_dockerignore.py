"""Regression tests for `.dockerignore` build-context hardening.

Implements Docker/BuildKit `moby/patternmatcher` semantics (UTF-8 BOM stripping,
root-anchored globs, `**` multi-segment matching, `*`/`?`/`[...]`/`[^...]`
single-segment Go `filepath.Match` wildcards, `#` comments, `!` negation,
POSIX `.`/`..` normalization, and parent-directory exclusion inheritance) and
verifies:
  1. All five `WALL-FOUNDER` families (case-insensitive & recursive), secrets,
     credentials, agent harness configs, test suites, caches, virtualenvs, and
     non-runtime repository trees are excluded.
  2. Every active rule line in `.dockerignore` is non-redundant (100% single-
     line deletion mutation kill rate).
  3. Every tracked runtime and stage-1 console build input (`git ls-files -z --
     packages web`, excluding `packages/**/tests` and `*.md`) plus `Dockerfile`,
     `.dockerignore`, and `packages/spine/requirements-runtime.txt` remains
     included.
  4. Zero tracked non-test Python modules under `packages/` import
     `packages.spine.tests` or relative `.tests` (AST-verified).
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
import posixpath
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[3]
DOCKERIGNORE = ROOT / '.dockerignore'


@dataclass(frozen=True)
class IgnoreRule:
    raw: str
    pattern: str
    exclusion: bool
    regex: re.Pattern[str]


def _translate_segment(segment: str) -> str:
    """Translate one non-'**' Docker glob segment (Go filepath.Match syntax) to regex."""
    out: list[str] = []
    i, n = 0, len(segment)
    while i < n:
        ch = segment[i]
        if ch == '\\' and i + 1 < n:
            out.append(re.escape(segment[i + 1]))
            i += 2
        elif ch == '*':
            # Within a non-standalone segment, Go filepath.Match treats every '*'
            # (including 'a**b') as matching non-separator characters only.
            out.append('[^/]*')
            i += 1
        elif ch == '?':
            out.append('[^/]')
            i += 1
        elif ch == '[':
            j = i + 1
            if j < n and segment[j] == '^':
                j += 1
            if j < n and segment[j] == ']':
                j += 1
            while j < n and segment[j] != ']':
                if segment[j] == '\\' and j + 1 < n:
                    j += 2
                else:
                    j += 1
            if j >= n:
                out.append(re.escape(ch))
                i += 1
            else:
                inner = segment[i + 1:j]
                out.append(f'(?!/)[{inner}]')
                i = j + 1
        else:
            out.append(re.escape(ch))
            i += 1
    return ''.join(out)


def _compile_docker_pattern(pattern: str) -> re.Pattern[str]:
    """Compile a cleaned POSIX `.dockerignore` pattern per Docker/BuildKit semantics."""
    raw_segs = pattern.split('/')
    segs: list[str] = []
    for seg in raw_segs:
        if seg == '**' and segs and segs[-1] == '**':
            continue
        segs.append(seg)
    parts: list[str] = []
    i, n = 0, len(segs)
    while i < n:
        seg = segs[i]
        if seg == '**':
            if n == 1:
                parts.append('.*')
            elif i == 0:
                parts.append('(?:.+/)?')
            elif i == n - 1:
                parts.append('(?:/.*)?')
            else:
                parts.append('/(?:.+/)?')
            i += 1
        else:
            if i > 0 and segs[i - 1] != '**':
                parts.append('/')
            parts.append(_translate_segment(seg))
            i += 1
    return re.compile(r'\A' + ''.join(parts) + r'\Z')


def _clean_pattern(raw_pattern: str) -> str:
    p = raw_pattern.strip()
    if not p:
        return ''
    p = posixpath.normpath(p).lstrip('/')
    if p == '.':
        return ''
    return p


def parse_dockerignore(text: str) -> list[IgnoreRule]:
    """Parse `.dockerignore` text into ordered IgnoreRule entries."""
    if text.startswith('\ufeff'):
        text = text[1:]
    rules: list[IgnoreRule] = []
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        stripped = line.strip()
        if stripped.startswith('!'):
            exclusion = False
            cleaned = _clean_pattern(stripped[1:])
        else:
            exclusion = True
            cleaned = _clean_pattern(stripped)
        if not cleaned:
            continue
        rules.append(
            IgnoreRule(
                raw=line,
                pattern=cleaned,
                exclusion=exclusion,
                regex=_compile_docker_pattern(cleaned),
            )
        )
    return rules


def _path_prefixes(rel_path: str) -> tuple[str, ...]:
    cleaned = _clean_pattern(rel_path)
    if not cleaned:
        return ()
    parts = cleaned.split('/')
    return tuple('/'.join(parts[:k]) for k in range(1, len(parts) + 1))


def is_excluded(rules: list[IgnoreRule], rel_path: str) -> bool:
    """Evaluate Docker `MatchesOrParentMatches` exclusion state for a context-relative path."""
    prefixes = _path_prefixes(rel_path)
    excluded = False
    for rule in rules:
        if any(rule.regex.match(candidate) for candidate in prefixes):
            excluded = rule.exclusion
    return excluded


def _tracked_files(*prefixes: str) -> list[str]:
    """Return tracked POSIX paths under `prefixes` from git's index (ruling 88)."""
    res = subprocess.run(
        ['git', '-C', str(ROOT), 'ls-files', '-z', '--', *prefixes],
        capture_output=True,
        check=True,
    )
    return [entry.decode('utf-8') for entry in res.stdout.split(b'\x00') if entry]


class TestDockerignoreMatcherSemantics(unittest.TestCase):
    """Self-tests verifying the matcher obeys Go `moby/patternmatcher` semantics."""

    def test_root_anchoring_bom_normpath_charclass_doublestar_and_negation(self):
        rules = parse_dockerignore(
            '\ufeff# comment line with leading UTF-8 BOM\n'
            '\n'
            '*DOSSIER*\n'
            './build/sub/../\n'
            '!build/keep.txt\n'
            'logs/app?.log\n'
            'chars/[^a].txt\n'
            '**/*.secret\n'
        )
        # Root-anchored wildcard matches root only, NOT nested paths.
        self.assertTrue(is_excluded(rules, 'FOUNDER_DOSSIER.txt'))
        self.assertFalse(is_excluded(rules, 'nested/MY_DOSSIER.json'))

        # Normalized directory pattern excludes directory and descendants; negation overrides.
        self.assertTrue(is_excluded(rules, 'build'))
        self.assertTrue(is_excluded(rules, './build/a/../out.bin'))
        self.assertFalse(is_excluded(rules, 'build/keep.txt'))

        # Single-char '?' wildcard stays within one segment.
        self.assertTrue(is_excluded(rules, 'logs/app1.log'))
        self.assertFalse(is_excluded(rules, 'logs/app12.log'))
        self.assertFalse(is_excluded(rules, 'logs/app/.log'))

        # Go filepath.Match negated character class '[^a]' excludes 'a' and '/'.
        self.assertTrue(is_excluded(rules, 'chars/b.txt'))
        self.assertFalse(is_excluded(rules, 'chars/a.txt'))
        self.assertFalse(is_excluded(rules, 'chars//.txt'))

        # '**/' matches zero or more leading directories.
        self.assertTrue(is_excluded(rules, 'root.secret'))
        self.assertTrue(is_excluded(rules, 'a/b/c/deep.secret'))

        # Non-standalone '**' inside a segment does not cross '/'; consecutive
        # standalone '**' segments collapse cleanly.
        seg_rules = parse_dockerignore('a**b\nx/**/**/y\n')
        self.assertTrue(is_excluded(seg_rules, 'axxxb'))
        self.assertFalse(is_excluded(seg_rules, 'a/b'))
        self.assertTrue(is_excluded(seg_rules, 'x/y'))
        self.assertTrue(is_excluded(seg_rules, 'x/m/n/y'))


class TestDockerignoreHardening(unittest.TestCase):
    """Verifies `.dockerignore` excludes all walled/secret/test/non-runtime paths with 100% rule utility."""

    MUST_EXCLUDE: tuple[str, ...] = (
        # VCS, CI, & agent harness configs (root & nested, case-insensitive .git)
        '.git/HEAD',
        '.GIT/HEAD',
        'packages/sub/.git/config',
        'packages/sub/.GIT/config',
        'web/vendor/.git/HEAD',
        '.github/workflows/road.yml',
        '.claude/settings.json',
        'packages/spine/.claude/settings.json',
        'packages/spine/.codex/config.toml',
        '.cursor/rules.json',
        'packages/spine/.cursor/settings.json',
        '.devin/config.yaml',
        'packages/spine/.devin/config.yaml',
        '.windsurf/rules.json',
        'packages/spine/.windsurf/rules.json',
        '.gemini/settings.json',
        'packages/spine/.gemini/settings.json',
        '.agents/skills.json',
        'packages/spine/.agents/skills.json',
        '.mcp.json',
        'web/.mcp.json',
        # Bytecode & web build caches (split so __pycache__ and .pyc do not mask each other)
        'packages/spine/__pycache__/x.txt',
        'packages/spine/orphan.pyc',
        'packages/spine/orphan.pyo',
        'packages/spine/orphan.pyd',
        'web/node_modules/pkg/index.js',
        'web/dist/index.html',
        'web/tsconfig.tsbuildinfo',
        # WALL-FOUNDER family 1: .env* / *.env / *.env.* (root, nested, suffix, uppercase)
        '.env',
        '.env.local',
        '.envrc',
        'prod.env',
        'PROD.ENV',
        'app.env.local',
        'packages/spine/.env',
        'packages/spine/.env.production',
        'packages/spine/.env_local',
        'packages/spine/.ENV',
        'web/.env-prod',
        'web/local.env',
        'web/prod.ENV.bak',
        # Private keys, certificates, keystores, local DBs, package-registry & SSH creds
        'certs/server.pem',
        'packages/spine/SERVER.PEM',
        'packages/spine/private.key',
        'packages/spine/PRIVATE.KEY',
        'web/dev.p12',
        'web/DEV.P12',
        'packages/spine/ca.pfx',
        'web/CA.PFX',
        'packages/spine/keystore.jks',
        'web/TRUST.JKS',
        'packages/spine/local.sqlite',
        'packages/spine/local.sqlite3',
        'web/DEV.SQLITE3',
        'packages/spine/local.db',
        'web/LOCAL.DB',
        '.npmrc',
        'web/.npmrc',
        'web/.NPMRC',
        'packages/spine/.Npmrc',
        'web/.npmrc.bak',
        'packages/spine/.npmrc.bak',
        'web/.NPMRC.BAK',
        '.pypirc',
        'packages/spine/.pypirc',
        'packages/spine/.PYPIRC',
        'web/.PyPiRc',
        'packages/spine/.pypirc.bak',
        # PostgreSQL credentials (.pgpass, .pg_service.conf, pg_service.conf)
        '.pgpass',
        'packages/spine/.pgpass',
        'packages/spine/.PGPASS',
        'web/.pgpass.bak',
        '.pg_service.conf',
        'packages/spine/.pg_service.conf',
        'packages/spine/pg_service.conf',
        'packages/spine/.PG_SERVICE.CONF',
        'web/PG_SERVICE.CONF',
        'web/pg_service.conf.bak',
        # SSH, Git, container, cloud credentials & keystores
        '.ssh/config',
        '.ssh/deploy_key',
        'packages/spine/.ssh/config',
        'packages/spine/.ssh/deploy_key',
        'web/.SSH/deploy_key',
        'id_rsa',
        'packages/spine/id_rsa.pub',
        'packages/spine/ID_RSA',
        'web/Id_Rsa.pub',
        'id_ed25519',
        'packages/spine/id_ed25519.pub',
        'packages/spine/ID_ED25519',
        'web/Id_Ed25519.pub',
        'id_ecdsa',
        'packages/spine/id_ecdsa.pub',
        'web/ID_ECDSA',
        'id_dsa',
        'packages/spine/id_dsa',
        'packages/spine/id_dsa.pub',
        'web/ID_DSA',
        '.git-credentials',
        'packages/spine/.git-credentials',
        'web/.GIT-CREDENTIALS',
        'packages/spine/.git-credentials.bak',
        '.netrc',
        'packages/spine/.netrc',
        'web/.NETRC',
        'packages/spine/.netrc.bak',
        '.docker/config.json',
        'packages/spine/.docker/config.json',
        'web/.DOCKER/config.json',
        '.kube/config',
        'packages/spine/.kube/config',
        'web/.KUBE/config',
        '.gnupg/secring.gpg',
        'packages/spine/.gnupg/secring.gpg',
        'web/.GNUPG/secring.gpg',
        '.config/gcloud/application_default_credentials.json',
        '.config/gcloud/active_config',
        'packages/spine/.config/gcloud/application_default_credentials.json',
        'web/.CONFIG/GCLOUD/application_default_credentials.json',
        'packages/spine/application_default_credentials.json',
        '.azure/accessTokens.json',
        'packages/spine/.azure/accessTokens.json',
        'web/.AZURE/accessTokens.json',
        'vault.kdbx',
        'packages/spine/secrets.kdbx',
        'web/VAULT.KDBX',
        '.aws/credentials',
        'packages/spine/.aws/config',
        'web/.AWS/credentials',
        'AuthKey.p8',
        'packages/spine/apns.p8',
        'web/KEY.P8',
        'prod.tfvars',
        'packages/spine/secrets.tfvars',
        'packages/spine/prod.tfvars.json',
        'web/PROD.TFVARS',
        'terraform.tfstate',
        'terraform.tfstate.backup',
        'packages/spine/PROD.TFSTATE',
        'web/app.tfstate.backup',
        # WALL-FOUNDER family 2: sheets (root, nested, prefix/suffix, mixed case)
        'sheets/roster.csv',
        'nested/sheets/roster.csv',
        'packages/spine/Sheets/roster.csv',
        'founder_sheets/roster.csv',
        'packages/spine/founder_sheets/roster.csv',
        'web/backup-Sheets/roster.csv',
        'packages/spine/sheets_copy/roster.csv',
        # WALL-FOUNDER family 3: exchange & standalone founder[-_]lane / sealed[-_]lane
        'exchange/rulings.txt',
        'packages/spine/Exchange/memo.json',
        'exchange/founder-lane/x.txt',
        'Exchange/sealed-lane/x.txt',
        'packages/spine/Exchange/founder-lane/note.txt',
        'founder-lane/notes.txt',
        'packages/spine/founder-lane/memo.json',
        'web/Founder-Lane/x.csv',
        'founder_lane/notes.txt',
        'packages/spine/founder_lane/memo.json',
        'web/Founder_Lane/x.csv',
        'packages/spine/copy_founder_lane/notes.txt',
        'sealed-lane/token.json',
        'packages/spine/sealed-lane/data.csv',
        'web/Sealed-Lane/y.txt',
        'sealed_lane/token.json',
        'packages/spine/sealed_lane/data.csv',
        'web/Sealed_Lane/y.txt',
        'packages/spine/copy_sealed_lane/token.json',
        # WALL-FOUNDER family 4: **DOSSIER** (root, nested, mixed case)
        'FOUNDER_DOSSIER.txt',
        'nested/MY_DOSSIER.json',
        'packages/spine/founder_dossier.txt',
        # WALL-FOUNDER family 5: crucible & standalone non-Markdown *ANSWERS*
        'crucible/boot.sh',
        'web/Crucible/notes.json',
        'crucible/ANSWERS.json',
        'Crucible/ANSWERS.json',
        'web/Crucible/answers.txt',
        'ANSWERS.json',
        'packages/spine/ANSWERS.txt',
        'web/answers_2026.csv',
        'crucible_answers.json',
        'packages/spine/crucible_answers.json',
        'web/CRUCIBLE_ANSWERS.JSON',
        # WALL-LAW Vision doc non-Markdown variants (root, nested, prefix, mixed case)
        '1_Vision.txt',
        'packages/spine/1_Vision.txt',
        'web/1_Vision.json',
        'web/1_VISION.pdf',
        'copy_1_Vision.txt',
        'packages/spine/copy_1_Vision.txt',
        'web/COPY_1_VISION.PDF',
        # Test suites under packages/**/tests (top-level & nested subpackage, case-insensitive)
        'packages/spine/tests/test_health_seam.py',
        'packages/spine/tests/fixtures/foo.json',
        'packages/spine/subpkg/tests/test_unit.py',
        'packages/spine/TESTS/test_health_seam.py',
        'packages/spine/Tests/fixtures/foo.json',
        'packages/spine/subpkg/Tests/test_unit.py',
        # Local caches, virtualenvs, OS & loop artifacts
        '.venv/bin/python',
        '.venv-py314/bin/python',
        'packages/spine/.venv/bin/python',
        'venv/bin/python',
        'packages/spine/venv/bin/python',
        '.pytest_cache/v',
        'packages/spine/.pytest_cache/v',
        '.coverage',
        'packages/.coverage',
        'packages/spine/.coverage',
        'packages/spine/.coverage.host.1234',
        'web/.COVERAGE',
        'libration_spine.egg-info/PKG-INFO',
        'packages/spine/spine.egg-info/PKG-INFO',
        'packages/libration_spine.EGG-INFO/SOURCES.txt',
        'web/.cache/x',
        '.DS_Store',
        'packages/spine/.DS_Store',
        '.loop_done',
        # Markdown docs & non-runtime repository trees
        'README.md',
        'README.MD',
        'packages/spine/proof/TSA_CHARTER.md',
        'packages/spine/statespec/TRANSITIONS.generated.md',
        'briefs/x.txt',
        'db/migrations/0001.sql',
        'design/x.html',
        'evals/run_evals.py',
        'evidence/x.json',
        'infra/fargate.tf',
        'research/x.txt',
        'road/scan.py',
        'scripts/x.sh',
        'session/x.txt',
        'specs/x.txt',
        'tools/x.py',
        'verifier/x.py',
        'work/tmp.txt',
        'loop.sh',
    )

    @classmethod
    def setUpClass(cls):
        cls.rules = parse_dockerignore(DOCKERIGNORE.read_text(encoding='utf-8'))

    def test_excludes_all_walled_secret_test_cache_and_non_runtime_paths(self):
        for path in self.MUST_EXCLUDE:
            with self.subTest(excluded_path=path):
                self.assertTrue(
                    is_excluded(self.rules, path),
                    f'expected .dockerignore to exclude {path!r}',
                )

    def test_every_rule_is_non_redundant_by_single_line_deletion_mutation(self):
        """Deleting any single active rule in `.dockerignore` must uncover at least one MUST_EXCLUDE path."""
        self.assertGreater(len(self.rules), 40, 'expected full hardened rule set')
        for idx, rule in enumerate(self.rules):
            mutated = self.rules[:idx] + self.rules[idx + 1:]
            uncovered = [p for p in self.MUST_EXCLUDE if not is_excluded(mutated, p)]
            with self.subTest(deleted_rule=rule.raw):
                self.assertTrue(
                    uncovered,
                    f'1-line deletion mutation survived for rule {rule.raw!r}: '
                    f'rule is redundant or lacks an unmasked exclusion fixture',
                )

    def test_retains_all_runtime_and_console_build_inputs(self):
        must_include = [
            'Dockerfile',
            '.dockerignore',
            'packages/spine/api/app.py',
            'packages/spine/api/oidc.py',
            'packages/spine/store/anchor.py',
            'packages/spine/proof/verify.py',
            'packages/spine/worker.py',
            'packages/spine/intake/worker.py',
            'packages/spine/pyproject.toml',
            'packages/spine/requirements-runtime.txt',
            'web/.gitignore',
            'web/package.json',
            'web/package-lock.json',
            'web/tsconfig.json',
            'web/vite.config.ts',
            'web/index.html',
            'web/src/main.tsx',
            'web/src/tokens.css',
            'web/src/console/console-shell.css',
            'web/src/FrontDoor.fixture.tsx',
            'web/src/ReportPage.test.tsx',
            'web/src/founder-browser-text-pins.test.tsx',
        ]
        for path in must_include:
            with self.subTest(included_path=path):
                self.assertFalse(
                    is_excluded(self.rules, path),
                    f'expected .dockerignore to include {path!r}',
                )

    def test_real_tracked_packages_and_web_runtime_trees_have_zero_accidental_drops(self):
        """Walk every tracked non-test, non-.md file under packages/ and web/ (`git ls-files -z`)."""
        tracked = _tracked_files('packages', 'web')
        checked_packages = 0
        checked_web = 0
        accidentally_excluded: list[str] = []

        for rel_posix in tracked:
            parts = rel_posix.split('/')
            is_packages = parts[0] == 'packages'
            if is_packages and 'tests' in parts[1:-1]:
                continue
            if Path(rel_posix).suffix.lower() == '.md':
                continue
            if is_packages:
                checked_packages += 1
            else:
                checked_web += 1
            if is_excluded(self.rules, rel_posix):
                accidentally_excluded.append(rel_posix)

        self.assertGreater(checked_packages, 50, 'packages/ tracked walk should inspect real runtime files')
        self.assertGreater(checked_web, 20, 'web/ tracked walk should inspect real console files')
        self.assertEqual(
            accidentally_excluded,
            [],
            f'tracked runtime/console files accidentally excluded by .dockerignore: {accidentally_excluded}',
        )

    def test_no_tracked_production_python_module_imports_tests_package(self):
        """AST-verify across `git ls-files -z -- packages` that no runtime module imports tests."""
        offenders: list[tuple[str, str]] = []
        checked = 0
        for rel_posix in _tracked_files('packages'):
            if not rel_posix.endswith('.py'):
                continue
            parts = rel_posix.split('/')
            if 'tests' in parts[1:-1]:
                continue
            checked += 1
            py_file = ROOT / rel_posix
            source = py_file.read_text(encoding='utf-8')
            tree = ast.parse(source, filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if 'tests' in alias.name.split('.'):
                            offenders.append((rel_posix, f'import {alias.name}'))
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ''
                    if 'tests' in mod.split('.') or any(alias.name == 'tests' for alias in node.names):
                        dots = '.' * node.level
                        names = ', '.join(alias.name for alias in node.names)
                        offenders.append((rel_posix, f'from {dots}{mod} import {names}'))
        self.assertGreater(checked, 50, 'should inspect tracked production Python modules')
        self.assertEqual(offenders, [], f'production modules must not import tests: {offenders}')


if __name__ == '__main__':
    unittest.main()
