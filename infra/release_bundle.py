#!/usr/bin/env python3
"""Build a release bundle for the gated migration runner (issue 556).

    python3 infra/release_bundle.py build --source TREE [--migrations DIR] --version V --out DIR

A bundle is a directory holding infra/migrate.sh, infra/migrate.py, the bootstrap files and the migration corpus,
beside RELEASE_MANIFEST.json: their SHA-256 digests as canonical JSON, with no timestamp. Its identity is the
SHA-256 of the manifest's bytes, so two builds of the same inputs and version have one identity. The runner
checks a bundle against its named `<version>@<manifest sha256>` before connecting (`check_release` in
infra/migrate.py, beside this file). Standard library only; nothing here connects to anything.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

def _load_migrate():
    if __package__:
        from . import migrate as _mod
        return _mod
    migrate_path = Path(__file__).resolve().with_name('migrate.py')
    for mod_name in ('infra.migrate', '_libration_infra_migrate'):
        if mod_name in sys.modules:
            existing = sys.modules[mod_name]
            existing_file = getattr(existing, '__file__', None)
            if type(existing_file) is str and Path(existing_file).resolve() == migrate_path:
                return existing
    spec = importlib.util.spec_from_file_location('_libration_infra_migrate', migrate_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(spec.name, None)
        raise
    return mod


migrate = _load_migrate()


def _as_path(value: object, *, label: str) -> Path:
    if type(value) is str:
        raw = value
    elif isinstance(value, os.PathLike):
        try:
            raw = os.fspath(value)
        except (TypeError, ValueError):
            raise ValueError(f'{label} must be a valid path') from None
        if type(raw) is not str:
            raise ValueError(f'{label} must be a valid path')
    else:
        raise ValueError(f'{label} must be a valid path')
    if not raw or '\x00' in raw:
        raise ValueError(f'{label} must be a valid path')
    return Path(raw)


def build(source: Path, migrations: Path | None, version: str, out: Path) -> tuple[str, int]:
    """Write the bundle under a staging name beside --out, then rename it into place: a refusal leaves no --out."""
    if type(version) is not str or not re.fullmatch(migrate.RELEASE_VERSION, version):
        raise ValueError('the version must be 1 to 64 of 0-9, A-Z, a-z, ".", "_", "-", '
                         'beginning with a letter or digit')
    source = _as_path(source, label='--source')
    out = _as_path(out, label='--out')
    if migrations is not None:
        migrations = _as_path(migrations, label='--migrations')
    if out.is_symlink() or (out.exists() and (not out.is_dir() or any(out.iterdir()))):
        raise ValueError('--out already exists and is not empty')
    files = {}
    for rel in migrate.BUNDLE_FILES:
        try:
            files[rel] = migrate._read(source, rel)  # One non-blocking, nofollow regular-file read.
        except ValueError as exc:
            if str(exc) == f'bundle file {migrate.shown(rel)} is missing':
                raise ValueError(f'required source file {migrate.shown(rel)} is missing') from None
            raise
    corpus = (
        migrate.capture(migrations)
        if migrations is not None
        else migrate.capture_subpath(source, 'db/migrations')
    )
    data = migrate.manifest_bytes(version, [[rel, hashlib.sha256(files[rel]).hexdigest()] for rel in files],
                                  [[m.version, m.name, m.sha] for m in corpus])
    staging = Path(tempfile.mkdtemp(prefix='.release-bundle-', dir=out.parent))
    try:
        for rel, body in [*files.items(), *(('db/migrations/' + m.name, m.source) for m in corpus),
                          (migrate.MANIFEST, data)]:
            (staging / rel).parent.mkdir(parents=True, exist_ok=True)
            (staging / rel).write_bytes(body)
        (staging / 'infra/migrate.sh').chmod(0o755)
        staging.chmod(0o755)
        os.rename(staging, out)  # Replaces only an empty directory; a non-empty one refuses.
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return hashlib.sha256(data).hexdigest(), len(corpus)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog='release_bundle.py', allow_abbrev=False,
                                     description=__doc__.split('\n\n')[0])
    commands = parser.add_subparsers(dest='command', required=True)
    builder = commands.add_parser('build', allow_abbrev=False)
    builder.add_argument('--source', required=True, type=Path)
    builder.add_argument('--migrations', type=Path)
    builder.add_argument('--version', required=True)
    builder.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        sha, count = build(args.source, args.migrations, args.version, args.out)
        print(f'release-bundle: built {migrate.shown(args.version)} manifest {sha} ({count} migrations)')
    except (ValueError, UnicodeError) as exc:
        print(f'release-bundle: REFUSED: {migrate.format_exception(exc)}', file=sys.stderr)
        return 1
    except OSError as exc:
        print(f'release-bundle: REFUSED: {migrate.format_oserror(exc)}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
