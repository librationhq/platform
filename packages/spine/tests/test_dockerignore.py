"""Regression tests for `.dockerignore` build-context hardening.

Implements Docker/BuildKit `patternmatcher` semantics (root-anchored globs,
`**` multi-segment matching, `*`/`?`/`[...]` single-segment wildcards, `#`
comments, `!` negation, and parent-directory exclusion inheritance) and
verifies:
  1. Secrets, credentials, walled governance paths, test suites, caches,
     virtualenvs, and non-runtime repository trees are excluded.
  2. Every runtime and stage-1 console build input (including `Dockerfile`,
     `.dockerignore`, `packages/spine/requirements-runtime.txt`, and
     `web/src/**/*.test.*` required by `tsc -b`) remains included.
  3. Zero non-test Python modules under `packages/` import `packages.spine.tests`
     or relative `.tests` (AST-verified).
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
DOCKERIGNORE = ROOT / '.dockerignore'
PACKAGES = ROOT / 'packages'
WEB = ROOT / 'web'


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
            if j < n and segment[j] in ('!', '^'):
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
                if inner.startswith('!'):
                    inner = '^' + inner[1:]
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
    p = re.sub(r'/+', '/', p)
    p = p.lstrip('/').rstrip('/')
    while p.startswith('./'):
        p = p[2:]
    return p


def parse_dockerignore(text: str) -> list[IgnoreRule]:
    """Parse `.dockerignore` text into ordered IgnoreRule entries."""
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
        if not cleaned or cleaned == '.':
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


class TestDockerignoreMatcherSemantics(unittest.TestCase):
    """Self-tests verifying the matcher obeys Docker/BuildKit patternmatcher semantics."""

    def test_root_anchoring_vs_doublestar_and_negation(self):
        rules = parse_dockerignore(
            '# comment line\n'
            '\n'
            '*DOSSIER*\n'
            'build/\n'
            '!build/keep.txt\n'
            'logs/app?.log\n'
            '**/*.secret\n'
        )
        # Root-anchored wildcard matches root only, NOT nested paths.
        self.assertTrue(is_excluded(rules, 'FOUNDER_DOSSIER.txt'))
        self.assertFalse(is_excluded(rules, 'nested/MY_DOSSIER.json'))

        # Directory pattern excludes directory and all descendants; negation overrides match.
        self.assertTrue(is_excluded(rules, 'build'))
        self.assertTrue(is_excluded(rules, 'build/out.bin'))
        self.assertFalse(is_excluded(rules, 'build/keep.txt'))

        # Single-char '?' wildcard stays within one segment.
        self.assertTrue(is_excluded(rules, 'logs/app1.log'))
        self.assertFalse(is_excluded(rules, 'logs/app12.log'))
        self.assertFalse(is_excluded(rules, 'logs/app/.log'))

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
    """Verifies `.dockerignore` excludes secrets, tests, and non-runtime trees while preserving runtime inputs."""

    @classmethod
    def setUpClass(cls):
        cls.rules = parse_dockerignore(DOCKERIGNORE.read_text(encoding='utf-8'))

    def test_excludes_tests_secrets_walled_paths_caches_and_non_runtime_trees(self):
        must_exclude = [
            # Test suite under packages/*/tests
            'packages/spine/tests/test_health_seam.py',
            'packages/spine/tests/fixtures/foo.json',
            'packages/spine/tests/golden/proof_export_v1_ca.pem',
            # Environment & secret files (root, nested, suffix variants, and uppercase)
            '.env',
            '.env.local',
            '.envrc',
            'prod.env',
            'PROD.ENV',
            'packages/spine/.env',
            'packages/spine/.env.production',
            'packages/spine/.env_local',
            'packages/spine/.ENV',
            'web/.env-prod',
            'web/local.env',
            # Private keys & certificates (case-insensitive)
            'certs/server.pem',
            'packages/spine/SERVER.PEM',
            'packages/spine/private.key',
            'packages/spine/PRIVATE.KEY',
            'web/dev.p12',
            'web/DEV.P12',
            'infra/ca.pfx',
            'infra/CA.PFX',
            # Walled governance paths (root, nested, and case variants)
            'sheets/roster.csv',
            'nested/sheets/roster.csv',
            'packages/spine/Sheets/roster.csv',
            'FOUNDER_DOSSIER.txt',
            'nested/MY_DOSSIER.json',
            'packages/spine/founder_dossier.txt',
            # Agent harness configs & non-runtime repository trees
            '.git/HEAD',
            '.github/workflows/road.yml',
            '.claude/settings.json',
            'packages/spine/.claude/settings.json',
            'packages/spine/.codex/config.toml',
            'web/.mcp.json',
            'briefs/x.txt',
            'design/x.html',
            'evals/run_evals.py',
            'exchange/x.txt',
            'research/x.txt',
            'specs/x.txt',
            'loop.sh',
            'db/migrations/0001.sql',
            'road/scan.py',
            'infra/fargate.tf',
            'tools/x.py',
            'crucible/ANSWERS.md',
            'verifier/x.py',
            'work/tmp.txt',
            'evidence/x.json',
            'scripts/x.sh',
            'session/x.txt',
            # Local caches, virtualenvs, compiled bytecode, OS/loop artifacts (root & nested)
            '.venv/bin/python',
            '.venv-py314/bin/python',
            'packages/spine/.venv/bin/python',
            'venv/bin/python',
            'packages/spine/venv/bin/python',
            '.pytest_cache/v',
            'packages/spine/.pytest_cache/v',
            'web/.cache/x',
            'web/dist/index.html',
            'web/node_modules/pkg/index.js',
            'web/tsconfig.tsbuildinfo',
            'packages/spine/__pycache__/x.pyc',
            'packages/spine/x.pyo',
            'packages/spine/x.pyd',
            '.DS_Store',
            'packages/spine/.DS_Store',
            '.loop_done',
            # Markdown documentation (root, nested, and uppercase)
            'README.md',
            'README.MD',
            'packages/spine/proof/TSA_CHARTER.md',
            'packages/spine/statespec/TRANSITIONS.generated.md',
        ]
        for path in must_exclude:
            with self.subTest(excluded_path=path):
                self.assertTrue(
                    is_excluded(self.rules, path),
                    f'expected .dockerignore to exclude {path!r}',
                )

    def test_retains_all_runtime_and_console_build_inputs(self):
        must_include = [
            'Dockerfile',
            '.dockerignore',
            'packages/spine/api/app.py',
            'packages/spine/worker.py',
            'packages/spine/intake/worker.py',
            'packages/spine/pyproject.toml',
            'packages/spine/requirements-runtime.txt',
            'web/package.json',
            'web/package-lock.json',
            'web/tsconfig.json',
            'web/vite.config.ts',
            'web/index.html',
            'web/src/main.tsx',
            'web/src/FrontDoor.fixture.tsx',
            'web/src/ReportPage.test.tsx',
        ]
        for path in must_include:
            with self.subTest(included_path=path):
                self.assertFalse(
                    is_excluded(self.rules, path),
                    f'expected .dockerignore to include {path!r}',
                )

    def test_real_packages_and_web_runtime_trees_have_zero_accidental_drops(self):
        """Walk every real non-test, non-.md file under packages/ and web/ to verify none is excluded."""
        ignored_dirs = {'__pycache__', 'node_modules', 'dist', '.cache', '.pytest_cache', 'venv'}
        ignored_names = {'tsconfig.tsbuildinfo', '.DS_Store'}
        ignored_suffixes = {'.pyc', '.pyo', '.pyd', '.md'}

        checked_packages = 0
        checked_web = 0
        accidentally_excluded: list[str] = []

        for tree, is_packages in ((PACKAGES, True), (WEB, False)):
            for path in sorted(tree.rglob('*')):
                if not path.is_file():
                    continue
                rel = path.relative_to(ROOT)
                parts = rel.parts
                if any(part in ignored_dirs or part.startswith('.venv') for part in parts[:-1]):
                    continue
                if is_packages and len(parts) >= 3 and parts[2] == 'tests':
                    continue
                if path.name in ignored_names or path.suffix.lower() in ignored_suffixes:
                    continue
                rel_posix = rel.as_posix()
                if is_packages:
                    checked_packages += 1
                else:
                    checked_web += 1
                if is_excluded(self.rules, rel_posix):
                    accidentally_excluded.append(rel_posix)

        self.assertGreater(checked_packages, 50, 'packages/ walk should inspect real runtime files')
        self.assertGreater(checked_web, 20, 'web/ walk should inspect real console files')
        self.assertEqual(
            accidentally_excluded,
            [],
            f'real runtime/console files accidentally excluded by .dockerignore: {accidentally_excluded}',
        )

    def test_no_production_python_module_imports_tests_package(self):
        """AST-verify that excluding `packages/*/tests` cannot break any runtime import."""
        offenders: list[tuple[str, str]] = []
        for py_file in sorted(PACKAGES.rglob('*.py')):
            rel_parts = py_file.relative_to(PACKAGES).parts
            if 'tests' in rel_parts:
                continue
            source = py_file.read_text(encoding='utf-8')
            tree = ast.parse(source, filename=str(py_file))
            rel_str = py_file.relative_to(ROOT).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if 'tests' in alias.name.split('.'):
                            offenders.append((rel_str, f'import {alias.name}'))
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ''
                    if 'tests' in mod.split('.') or any(alias.name == 'tests' for alias in node.names):
                        dots = '.' * node.level
                        names = ', '.join(alias.name for alias in node.names)
                        offenders.append((rel_str, f'from {dots}{mod} import {names}'))
        self.assertEqual(offenders, [], f'production modules must not import tests: {offenders}')


if __name__ == '__main__':
    unittest.main()
