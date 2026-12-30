#!/usr/bin/env python3
"""Prepare the gated release's captured SQL; replace this process with psql.

No migration is edited on disk. The historical BEGIN and COMMIT stay in the
stream; ledger reconciliation is inserted immediately before the final COMMIT.
This is a deliberately narrow transactional-SQL envelope, not a SQL parser or
general migration framework. Unsupported envelopes fail before connecting.

The schema owner and reviewed migrations are trusted. Advisory locking
serializes cooperating release runners, not arbitrary owner/superuser SQL.
"""
from __future__ import annotations

from collections.abc import Mapping, MappingView, Sequence, Set as AbstractSet
from dataclasses import FrozenInstanceError, dataclass
import errno
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from types import MappingProxyType, ModuleType

PLACEHOLDER = '(computed by the apply harness at apply time)'
# Stable, database-local, two-int advisory key; every release uses this key.
LOCK = '1279873618, 1296648018'
# How long a release may hold a campus up without working. Whoever comes after a session that waits for a table waits
# behind it, so the server ends the wait, also when nobody is left at the other end. 3 s: longer than PostgreSQL's
# deadlock_timeout (1 s), after which an automatic vacuum in the way gives way. The second limit ends a release that
# falls silent inside a migration and keeps its tables; psql sends the next statement within milliseconds. Neither ends
# a statement that works, however long. A value named in the address stands. The sentence (DRAFT wording) is said
# before the first wait, because psql runs nothing more of its script after an error.
BRIEFLY = """DO $release$ BEGIN
 PERFORM set_config(name, value, false)
 FROM (VALUES ('lock_timeout', '3s'), ('idle_in_transaction_session_timeout', '10s')) AS brief(name, value)
 JOIN pg_catalog.pg_settings USING (name) WHERE source <> 'client';
END $release$;
\\echo 'migrate: if this release stops with "lock timeout", another database session stood in its way. The migration that waited changed nothing, those reported as applied are complete and stay, and nobody waits behind this release any more. The same command may be run again.'
"""
# Outside reviewed routine bodies, these controls belong to the runner.
PARSING_CONTROLS = frozenset({
    b'STANDARD_CONFORMING_STRINGS', b'CLIENT_ENCODING',
    b'BACKSLASH_QUOTE', b'SET_CONFIG',
})
_MIGRATION_NAME_RE = re.compile(r'[0-9]{4}_[a-z0-9_]+\.sql')
_MIGRATION_VERSION_RE = re.compile(r'[0-9]{4}')
_SHA256_RE = re.compile(r'[0-9a-f]{64}')
_MISSING = object()


@dataclass(frozen=True)
class Migration:
    __slots__ = ('name', 'version', 'source', 'sha', 'commit_start')
    name: str
    version: str
    source: bytes
    sha: str
    commit_start: int

    def __init__(self, name: str, version: str, source: bytes, sha: str, commit_start: int) -> None:
        if (
            getattr(self, 'name', _MISSING) is not _MISSING
            or getattr(self, 'version', _MISSING) is not _MISSING
            or getattr(self, 'source', _MISSING) is not _MISSING
            or getattr(self, 'sha', _MISSING) is not _MISSING
            or getattr(self, 'commit_start', _MISSING) is not _MISSING
        ):
            raise FrozenInstanceError('cannot reinitialize frozen Migration')
        super().__setattr__('name', name)
        super().__setattr__('version', version)
        super().__setattr__('source', source)
        super().__setattr__('sha', sha)
        super().__setattr__('commit_start', commit_start)


def statements(source: bytes):
    """Locate top-level semicolons, respecting PostgreSQL lexical quoting.

    Handles nested block comments, line comments, doubled quotes, E-string
    escapes, quoted identifiers and dollar bodies. Offsets are BYTE offsets.
    No psql commands, NULs, unterminated tokens or unclosed statements accepted.
    Unicode-escaped U& tokens are unsupported. Unquoted tokens are ASCII-only.
    UTF-8 remains supported in comments, strings,
    dollar bodies and quoted identifiers; use quotes for a Unicode identifier.
    The accepted dialect keeps standard_conforming_strings on. SQL-standard
    unquoted BEGIN ATOMIC routine bodies are outside this narrow envelope.
    """
    if type(source) is not bytes:
        raise ValueError('SQL source must be bytes')
    source.decode('utf-8', errors='strict')
    if b'\x00' in source:
        raise ValueError('NUL in SQL')
    i, start, tokens = 0, None, []
    escape_continuation = False
    while i < len(source):
        c = source[i:i+1]
        if c in b' \t\r\n\f\v':
            i += 1; continue
        if source[i:i+2] == b'--':
            # PostgreSQL ends a line comment at CR as well as LF. Preserve
            # both bytes; normalizing them would change the hashed source.
            ends = [source.find(c, i+2) for c in (b'\r', b'\n')]
            end = min((n for n in ends if n >= 0), default=len(source))
            i = end+1
            continue
        if source[i:i+2] == b'/*':
            depth = 1; i += 2
            while i < len(source) and depth:
                pair = source[i:i+2]
                if pair == b'/*': depth += 1; i += 2
                elif pair == b'*/': depth -= 1; i += 2
                else: i += 1
            if depth: raise ValueError('unterminated block comment')
            continue
        if start is None: start = i
        if c == b'\\':
            raise ValueError('psql commands/backslashes outside literals are unsupported')
        # U& tokens decode identifier/string escapes in PostgreSQL. This lexer
        # does not decode them, so it cannot check their control names. Direct
        # UTF-8 quoted identifiers and values remain supported instead.
        if source[i:i+2].upper() == b'U&' and source[i+2:i+3] in (b"'", b'"'):
            raise ValueError('Unicode-escaped SQL tokens are unsupported; use UTF-8 quoted text')
        if c in (b"'", b'"'):
            if c == b"'" and escape_continuation:
                raise ValueError('E-string continuation is unsupported; use one E-string')
            escaped = c == b"'" and i > 0 and source[i-1:i].upper() == b'E' and (
                i == 1 or not re.match(rb'[A-Za-z0-9_$]', source[i-2:i-1]))
            j = i+1
            while j < len(source):
                if escaped and source[j:j+1] == b'\\': j += 2; continue
                if source[j:j+1] == c:
                    if source[j+1:j+2] == c: j += 2; continue
                    break
                j += 1
            if j >= len(source): raise ValueError('unterminated quoted token')
            token = source[i+1:j].upper()
            # Both quoted identifiers and set_config strings are covered.
            if token in PARSING_CONTROLS:
                raise ValueError('parsing/encoding controls and set_config belong to the runner')
            tokens.append(b'LITERAL' if c == b"'" else token)
            # Do not admit E-string continuation: the real psql witness splits
            # an escaped quote in the continuation differently from this lexer.
            escape_continuation = escaped
            i = j+1; continue
        escape_continuation = False
        if c == b'$':
            match = re.match(rb'\$(?:[A-Za-z_][A-Za-z_0-9]*)?\$', source[i:])
            if not match: raise ValueError('unsupported dollar token')
            tag = match.group(); j = source.find(tag, i+len(tag))
            if j < 0: raise ValueError('unterminated dollar body')
            tokens.append(b'LITERAL'); i = j+len(tag); continue
        # The E-prefix boundary below is defined over ASCII identifier bytes.
        # Refuse the entire unsupported unquoted Unicode alphabet rather than
        # mistaking a UTF-8 continuation byte before E for a token boundary.
        if source[i] >= 128:
            raise ValueError('non-ASCII unquoted SQL tokens are unsupported; quote Unicode identifiers')
        word = re.match(rb'[A-Za-z_][A-Za-z_0-9$]*', source[i:])
        if word:
            token = word.group().upper()
            if token in PARSING_CONTROLS:
                raise ValueError('parsing/encoding controls and set_config belong to the runner')
            tokens.append(token); i += len(word.group()); continue
        if c == b';':
            if not tokens: raise ValueError('empty SQL statement')
            yield start, i+1, tokens
            start, tokens = None, []
        else:
            tokens.append(c)
        i += 1
    if tokens: raise ValueError('SQL statement missing terminal semicolon')


def _snapshot_bundle_files(bundle_files: Mapping[str, bytes]) -> dict[str, bytes]:
    """Single-pass snapshot of bundle_files into a plain dict[str, bytes] with exact str/bytes types."""
    if not isinstance(bundle_files, Mapping):
        raise ValueError('verified bundle files must be a mapping')
    try:
        raw_items = tuple(bundle_files.items())
    except (AttributeError, TypeError):
        raise ValueError('verified bundle files must yield (str, bytes) pairs') from None
    snapshot: dict[str, bytes] = {}
    for item in raw_items:
        if type(item) is not tuple or len(item) != 2:
            raise ValueError('verified bundle files must yield (str, bytes) pairs')
        rel, body = item
        if type(rel) is not str:
            raise ValueError('verified bundle file keys must be str')
        if type(body) is not bytes:
            raise ValueError(f'verified bundle bytes invalid for {shown(rel)}')
        if rel in snapshot:
            raise ValueError(f'duplicate verified bundle key: {shown(rel)}')
        snapshot[rel] = body
    return snapshot


class CapturedCorpus(list):
    """Immutable list[Migration] carrying the verified BUNDLE_FILES bytes from check_release()."""

    __slots__ = ('bundle_files',)

    def __init__(self, migrations: Sequence[Migration], bundle_files: Mapping[str, bytes]):
        if type(self) is not CapturedCorpus or getattr(self, 'bundle_files', _MISSING) is not _MISSING:
            raise TypeError('verified release corpus is immutable')
        if isinstance(migrations, CapturedCorpus) and type(migrations) is not CapturedCorpus:
            raise TypeError('CapturedCorpus cannot wrap a CapturedCorpus subclass')
        snapped = tuple(migrations)
        if not all(type(m) is Migration for m in snapped):
            raise TypeError('CapturedCorpus requires Migration items')
        frozen_files = MappingProxyType(_snapshot_bundle_files(bundle_files))
        if getattr(self, 'bundle_files', _MISSING) is not _MISSING:
            raise TypeError('verified release corpus is immutable')
        super().__init__(snapped)
        super().__setattr__('bundle_files', frozen_files)

    def _immutable(self, *args, **kwargs):
        raise TypeError('verified release corpus is immutable')

    __setattr__ = _immutable
    __delattr__ = _immutable
    __setitem__ = _immutable
    __delitem__ = _immutable
    append = _immutable
    extend = _immutable
    insert = _immutable
    pop = _immutable
    remove = _immutable
    clear = _immutable
    reverse = _immutable
    sort = _immutable
    __iadd__ = _immutable
    __imul__ = _immutable


class CheckedRelease(tuple):
    """Verified release bundle from a single _read() pass per file.

    Unpacks as (version, sha, migrations) and exposes .version, .sha, .migrations, .files.
    """

    __slots__ = ()

    def __new__(cls, version: str, sha: str, migrations: CapturedCorpus):
        if type(version) is not str or type(sha) is not str:
            raise TypeError('CheckedRelease requires str version and sha')
        if type(migrations) is not CapturedCorpus:
            raise TypeError('CheckedRelease requires a CapturedCorpus')
        raw_files = getattr(migrations, 'bundle_files', _MISSING)
        if type(raw_files) is not MappingProxyType:
            raise TypeError('CheckedRelease requires an initialized CapturedCorpus')
        return super().__new__(cls, (version, sha, migrations))

    @property
    def version(self) -> str:
        return self[0]

    @property
    def sha(self) -> str:
        return self[1]

    @property
    def migrations(self) -> CapturedCorpus:
        return self[2]

    @property
    def files(self) -> Mapping[str, bytes]:
        return self[2].bundle_files


def _validate_migration_envelope(name: str, source: bytes) -> int:
    """Validate one migration's BEGIN; ... COMMIT; SQL envelope and return the final COMMIT; byte offset."""
    parts = list(statements(source))
    if len(parts) < 3 or parts[0][2] != [b'BEGIN'] or parts[-1][2] != [b'COMMIT']:
        raise ValueError(f'{name}: expected one BEGIN; ... COMMIT; envelope')
    tenant_local = [b'SET', b'LOCAL', b'APP', b'.', b'TENANT_ID', b'=', b'LITERAL']
    for _, _, tokens in parts[1:-1]:
        # The complete historical corpus has precisely this top-level SET
        # form (0001 and 0092). RESET/DISCARD could restore hostile defaults
        # without spelling any of the parsing controls above.
        if (tokens[0] in {b'RESET', b'DISCARD'} or
            (tokens[0] == b'SET' and tokens != tenant_local)):
            raise ValueError(f'{name}: only SET LOCAL app.tenant_id = literal is supported')
        if tokens[0] in {b'BEGIN', b'START', b'COMMIT', b'END', b'ABORT', b'ROLLBACK',
                         b'SAVEPOINT', b'RELEASE', b'PREPARE'}:
            raise ValueError(f'{name}: internal transaction control is unsupported')
        if b'BEGIN' in tokens or b'ATOMIC' in tokens:
            raise ValueError(f'{name}: unquoted routine body is unsupported')
    return parts[-1][0]


def capture_sources(entries: Sequence[tuple[str, bytes]]) -> list[Migration]:
    """Validate and capture migrations from already-read (name, bytes) pairs without reopening disk."""
    if isinstance(entries, (str, bytes, bytearray, memoryview, Mapping, MappingView, AbstractSet)):
        raise ValueError('migration entries must be an ordered sequence')
    try:
        raw_entries = tuple(entries)
    except TypeError:
        raise ValueError('migration entries must be an ordered sequence') from None
    if not raw_entries:
        raise ValueError('no migration files')
    clean_entries: list[tuple[str, bytes]] = []
    versions: list[str] = []
    for entry in raw_entries:
        if isinstance(entry, (str, bytes, bytearray, memoryview, Mapping, MappingView, AbstractSet)):
            raise ValueError('migration entry must be a (name, source) pair')
        try:
            pair = tuple(entry)
        except TypeError:
            raise ValueError('migration entry must be a (name, source) pair') from None
        if len(pair) != 2:
            raise ValueError('migration entry must be a (name, source) pair')
        name, source = pair
        if type(name) is not str or not _MIGRATION_NAME_RE.fullmatch(name):
            raise ValueError(f'unsupported migration filename: {shown(name)}')
        if type(source) is not bytes:
            raise ValueError(f'{shown(name)}: migration source must be bytes')
        clean_entries.append((name, source))
        versions.append(name[:4])
    if len(set(versions)) != len(versions):
        raise ValueError('duplicate migration version')
    if versions != [f'{i:04d}' for i in range(1, len(clean_entries) + 1)]:
        raise ValueError('migration versions must be contiguous from 0001')
    result: list[Migration] = []
    for (name, source), version in zip(clean_entries, versions):
        commit_start = _validate_migration_envelope(name, source)
        result.append(Migration(name, version, source, hashlib.sha256(source).hexdigest(), commit_start))
    return result


def _capture_fd(dfd: int) -> list[Migration]:
    try:
        names = sorted(name for name in os.listdir(dfd) if name.endswith('.sql'))
    except OSError:
        raise ValueError('migration directory cannot be read') from None
    if not names:
        raise ValueError('no migration files')
    versions = []
    for name in names:
        if not re.fullmatch(r'[0-9]{4}_[a-z0-9_]+\.sql', name):
            raise ValueError(f'unsupported migration filename: {shown(name)}')
        versions.append(name[:4])
    if len(set(versions)) != len(versions):
        raise ValueError('duplicate migration version')
    if versions != [f'{i:04d}' for i in range(1, len(names) + 1)]:
        raise ValueError('migration versions must be contiguous from 0001')
    # Exactly one non-blocking, nofollow regular-file read per entry; execution never reopens it.
    entries: list[tuple[str, bytes]] = []
    for name in names:
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise ValueError(f'migration file {shown(name)} is a link') from None
            raise ValueError(f'migration file {shown(name)} cannot be read') from None
        try:
            try:
                is_reg = stat.S_ISREG(os.fstat(fd).st_mode)
            except OSError:
                raise ValueError(f'migration file {shown(name)} cannot be read') from None
            if not is_reg:
                raise ValueError(f'migration file {shown(name)} is not a regular file')
        except BaseException:
            os.close(fd)
            raise
        try:
            with os.fdopen(fd, 'rb') as stream:
                data = stream.read()
        except OSError:
            raise ValueError(f'migration file {shown(name)} cannot be read') from None
        entries.append((name, data))
    return capture_sources(entries)


def capture(directory: Path) -> list[Migration]:
    dfd = None
    try:
        try:
            dfd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        except OSError:
            raise ValueError('migration directory cannot be opened') from None
        return _capture_fd(dfd)
    finally:
        if dfd is not None:
            os.close(dfd)


def capture_subpath(root: Path, rel: str) -> list[Migration]:
    """Capture migrations from a subpath under root, refusing symlinks at every subpath component."""
    parts = rel.split('/')
    if not parts or any(part in ('', '.', '..') for part in parts):
        raise ValueError(f'bundle path {shown(rel)} cannot be opened')
    dfd = None
    try:
        try:
            dfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        except OSError:
            raise ValueError('migration directory cannot be opened') from None
        for part in parts:
            try:
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)
            except OSError as exc:
                if exc.errno == errno.ELOOP:
                    raise ValueError(f'bundle path {shown(rel)} is a link') from None
                if exc.errno == errno.ENOTDIR:
                    try:
                        if stat.S_ISLNK(os.lstat(part, dir_fd=dfd).st_mode):
                            raise ValueError(f'bundle path {shown(rel)} is a link') from None
                    except OSError:
                        pass
                raise ValueError('migration directory cannot be opened') from None
            os.close(dfd)
            dfd = next_fd
        return _capture_fd(dfd)
    finally:
        if dfd is not None:
            os.close(dfd)


def verify_sql(count: str) -> str:
    # Symmetric EXCEPT plus cardinality protects duplicates and unexpected rows.
    return f"""
IF (SELECT count(*) FROM spine.schema_migrations) <> {count}
OR EXISTS (
 (SELECT version, file_sha256 FROM spine.schema_migrations
  EXCEPT SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= {count})
 UNION ALL
 (SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= {count}
  EXCEPT SELECT version, file_sha256 FROM spine.schema_migrations)
) THEN
 RAISE EXCEPTION 'migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)';
END IF;
"""


_REQUIRED_BOOTSTRAP_FILES = (
    'db/__init__.py',
    'db/bootstrap.py',
    'db/bootstrap/pre0046_ri_always_v1.sql',
)


def _validate_bundle_files(bundle_files: Mapping[str, bytes]) -> dict[str, bytes]:
    snapshot = _snapshot_bundle_files(bundle_files)
    validated: dict[str, bytes] = {}
    for rel in _REQUIRED_BOOTSTRAP_FILES:
        body = snapshot.get(rel)
        if type(body) is not bytes:
            raise ValueError(f'verified bundle bytes missing for {rel}')
        validated[rel] = body
    return validated


def _load_verified_bootstrap(bundle_files: Mapping[str, bytes]):
    """Load db/__init__.py and db/bootstrap.py strictly from verified in-memory bytes (zero disk reads)."""
    verified = _validate_bundle_files(bundle_files)
    init_bytes = verified['db/__init__.py']
    bootstrap_bytes = verified['db/bootstrap.py']
    root = Path(__file__).resolve().parents[1]
    pkg_name = '_libration_verified_db'
    mod_name = f'{pkg_name}.bootstrap'

    pkg = ModuleType(pkg_name)
    pkg.__file__ = str(root / 'db/__init__.py')
    pkg.__path__ = []
    pkg.__package__ = pkg_name

    mod = ModuleType(mod_name)
    mod.__file__ = str(root / 'db/bootstrap.py')
    mod.__package__ = pkg_name
    mod._VERIFIED_CODE = bootstrap_bytes
    mod._VERIFIED_PACKAGE = init_bytes

    prev_pkg = sys.modules.get(pkg_name)
    prev_mod = sys.modules.get(mod_name)
    sys.modules[pkg_name] = pkg
    sys.modules[mod_name] = mod
    try:
        exec(compile(init_bytes, pkg.__file__, 'exec'), pkg.__dict__)
        exec(compile(bootstrap_bytes, mod.__file__, 'exec'), mod.__dict__)
    finally:
        if prev_pkg is None:
            sys.modules.pop(pkg_name, None)
        else:
            sys.modules[pkg_name] = prev_pkg
        if prev_mod is None:
            sys.modules.pop(mod_name, None)
        else:
            sys.modules[mod_name] = prev_mod
    return mod


def _bootstrap():
    """db.bootstrap imported from disk for non-bundled runs only."""
    root = str(Path(__file__).resolve().parents[1])
    if sys.path[:1] != [root]:
        sys.path.insert(0, root)
    from db import bootstrap
    return bootstrap


def _validate_migrations(migrations: Sequence[Migration]) -> tuple[Migration, ...]:
    """Single-pass snapshot and full field/envelope validation of Migration items."""
    if isinstance(migrations, (str, bytes, bytearray, memoryview, Mapping, MappingView, AbstractSet)):
        raise ValueError('migrations must be an ordered sequence')
    try:
        snapped = tuple(migrations)
    except TypeError:
        raise ValueError('migrations must be an ordered sequence') from None
    if not snapped:
        raise ValueError('no migration files')
    validated: list[Migration] = []
    versions: list[str] = []
    for m in snapped:
        if type(m) is not Migration:
            raise ValueError('migrations must contain Migration instances')
        name = getattr(m, 'name', _MISSING)
        version = getattr(m, 'version', _MISSING)
        source = getattr(m, 'source', _MISSING)
        sha = getattr(m, 'sha', _MISSING)
        commit_start = getattr(m, 'commit_start', _MISSING)
        if (
            name is _MISSING
            or version is _MISSING
            or source is _MISSING
            or sha is _MISSING
            or commit_start is _MISSING
        ):
            raise ValueError('migration instance is missing required fields')
        if type(name) is not str or not _MIGRATION_NAME_RE.fullmatch(name):
            raise ValueError(f'unsupported migration filename: {shown(name)}')
        if (
            type(version) is not str
            or not _MIGRATION_VERSION_RE.fullmatch(version)
            or version != name[:4]
        ):
            raise ValueError(f'{name}: invalid migration version')
        if type(source) is not bytes:
            raise ValueError(f'{name}: migration source must be bytes')
        if type(sha) is not str or not _SHA256_RE.fullmatch(sha):
            raise ValueError(f'{name}: invalid migration digest')
        if hashlib.sha256(source).hexdigest() != sha:
            raise ValueError(f'{name}: migration digest does not match source')
        if type(commit_start) is not int:
            raise ValueError(f'{name}: commit_start must be an int')
        expected_commit_start = _validate_migration_envelope(name, source)
        if commit_start != expected_commit_start:
            raise ValueError(f'{name}: commit_start does not point to final COMMIT;')
        validated.append(Migration(name, version, source, sha, commit_start))
        versions.append(version)
    if len(set(versions)) != len(versions):
        raise ValueError('duplicate migration version')
    if versions != [f'{i:04d}' for i in range(1, len(validated) + 1)]:
        raise ValueError('migration versions must be contiguous from 0001')
    return tuple(validated)


def script(migrations: Sequence[Migration], *, bundle_files: Mapping[str, bytes] | None = None) -> bytes:
    if isinstance(migrations, CapturedCorpus) and type(migrations) is not CapturedCorpus:
        raise ValueError('CapturedCorpus subclasses are not accepted')
    if type(migrations) is CapturedCorpus:
        raw_attached = getattr(migrations, 'bundle_files', _MISSING)
        if type(raw_attached) is not MappingProxyType:
            raise ValueError('verified release corpus has invalid bundle files')
        attached_files: dict[str, bytes] | None = _snapshot_bundle_files(raw_attached)
    else:
        attached_files = None
    snapped_migrations = _validate_migrations(migrations)
    if attached_files is not None:
        if bundle_files is not None:
            supplied_files = _snapshot_bundle_files(bundle_files)
            if supplied_files != attached_files:
                raise ValueError('conflicting verified bundle files')
        verified_files: dict[str, bytes] | None = attached_files
    elif bundle_files is not None:
        verified_files = _snapshot_bundle_files(bundle_files)
    else:
        verified_files = None
    if verified_files is not None:
        verified = _validate_bundle_files(verified_files)
        bridge_bytes = verified['db/bootstrap/pre0046_ri_always_v1.sql']
        bridge_sha = hashlib.sha256(bridge_bytes).hexdigest()
        expected_impl_sha = hashlib.sha256(
            verified['db/bootstrap.py'] + b'\0' + verified['db/__init__.py']
        ).hexdigest()
        bootstrap = _load_verified_bootstrap(verified)
        captured = bootstrap.from_sources(
            tuple(bootstrap.Source(m.name, m.version, m.source, m.sha) for m in snapped_migrations),
            ledger_mode='reconciled',
            bridge_source=bridge_bytes,
            expected_bridge_sha=bridge_sha,
        )
        if captured.bridge is not None:
            if captured.bridge.artifact_sha != bridge_sha:
                raise ValueError('bootstrap bridge digest differs from verified bundle')
            if captured.bridge.implementation_sha != expected_impl_sha:
                raise ValueError('bootstrap implementation digest differs from verified bundle')
    else:
        root = Path(__file__).resolve().parents[1]
        if _manifest_present_at_root(root):
            raise ValueError('verified bundle files are required when a release manifest is present')
        bootstrap = _bootstrap()
        captured = bootstrap.from_sources(
            tuple(bootstrap.Source(m.name, m.version, m.source, m.sha) for m in snapped_migrations),
            ledger_mode='reconciled',
        )
    count = len(snapped_migrations)
    rows = ',\n'.join(f"({i},'{m.version}','{m.sha}')" for i, m in enumerate(snapped_migrations, 1))
    out = [f"""SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET backslash_quote = on;
SET app.tenant_id = '';
SET search_path = public;
DO $release$ BEGIN
 IF current_setting('server_encoding') <> 'UTF8'
 OR current_setting('client_encoding') <> 'UTF8'
 OR current_setting('standard_conforming_strings') <> 'on'
 OR current_setting('backslash_quote') <> 'on' THEN
  RAISE EXCEPTION 'migrate: UTF8 client/server and known string parsing are required';
 END IF;
 IF NOT pg_try_advisory_lock({LOCK}) THEN
  RAISE EXCEPTION 'migrate: release lock busy; refused without migration writes; rerun to reread state';
 END IF;
END $release$;
-- RELEASE_LOCKED
{BRIEFLY}CREATE TEMP TABLE release_manifest (ordinal int PRIMARY KEY, version text UNIQUE NOT NULL, sha text NOT NULL);
INSERT INTO pg_temp.release_manifest VALUES {rows};
CREATE TEMP TABLE release_state (applied int NOT NULL);
DO $release$ DECLARE n int; BEGIN
 IF to_regclass('spine.schema_migrations') IS NULL THEN
  IF EXISTS (SELECT FROM pg_namespace WHERE nspname='spine') THEN
   RAISE EXCEPTION 'migrate: spine exists without its ledger; ambiguous history';
  END IF;
  n := 0;
 ELSE
  SELECT count(*) INTO n FROM spine.schema_migrations;
  IF n=0 THEN RAISE EXCEPTION 'migrate: existing empty ledger; ambiguous history'; END IF;
  {verify_sql('n')}
 END IF;
 INSERT INTO pg_temp.release_state VALUES (n);
END $release$;
SELECT applied AS release_applied FROM pg_temp.release_state \\gset
""".encode()]
    for i, m in enumerate(snapped_migrations, 1):
        out.append(f"SELECT :release_applied < {i} AS release_pending \\gset\n\\if :release_pending\n".encode())
        if m.version == '0046' and captured.bridge is not None:
            bridge = captured.bridge
            out.append(f"\\echo migrate: bootstrap captured {bridge.identity} sql_sha {bridge.sha}\n".encode())
            out.append(bridge.source)
            out.append(b'-- RELEASE_AFTER_BRIDGE 0046\n')
        if m.version == '0047':
            out.append(bootstrap.PRE47)
        # Historical source slices still reconstruct exact original bytes.
        # The separate bridge is emitted only inside pending0046's branch.
        out.append(m.source[:m.commit_start])
        out.append(f"""
SET LOCAL app.tenant_id = '';
DO $release$ DECLARE changed int; BEGIN
 UPDATE spine.schema_migrations SET file_sha256='{m.sha}'
  WHERE version='{m.version}' AND file_sha256='{PLACEHOLDER}';
 GET DIAGNOSTICS changed = ROW_COUNT;
 IF changed <> 1 THEN RAISE EXCEPTION 'migrate: {m.version} did not self-record exactly once with its placeholder'; END IF;
 {verify_sql(str(i))}
END $release$;
-- RELEASE_BEFORE_COMMIT {m.version}
""".encode())
        if m.version == '0046' and captured.bridge is not None:
            # Compare original45 rows separately while0046 can still roll back.
            out.append(bootstrap.ledger_guard())
        out.append(m.source[m.commit_start:])
        out.append(f"\n-- RELEASE_AFTER_COMMIT {m.version}\n\\echo migrate: applied {m.name} sha {m.sha}\n\\endif\n".encode())
    out.append(f"""-- RELEASE_FINAL_VERIFY
DO $release$ BEGIN
 {verify_sql(str(count))}
END $release$;
\\echo migrate: verified {count} captured migrations; previously applied :release_applied
""".encode())
    # Session lock releases on psql disconnect, after the final check.
    return b''.join(out)


# Issue 556: a release bundle is this runner, the bootstrap files and the corpus, beside a canonical manifest of
# their SHA-256 digests. Its identity is the manifest's own SHA-256. infra/release_bundle.py builds one.
MANIFEST = 'RELEASE_MANIFEST.json'
BUNDLE_FORMAT = 'libration-release-bundle/1'
BUNDLE_FILES = ('db/__init__.py', 'db/bootstrap.py', 'db/bootstrap/pre0046_ri_always_v1.sql',
                'infra/migrate.py', 'infra/migrate.sh')
BUNDLE_DIRS = ('', 'db', 'db/bootstrap', 'db/migrations', 'infra')
RELEASE_VERSION = r'[0-9A-Za-z][0-9A-Za-z._-]{0,63}'
SHA256 = r'[0-9a-f]{64}'


def _coerce_exact_str(value: object) -> str:
    if type(value) is str:
        return value
    if issubclass(type(value), str):
        return str.__str__(value)
    try:
        rendered = str(value)
    except Exception:
        try:
            name = type(value).__name__
        except Exception:
            return '<error>'
        if issubclass(type(name), str):
            raw_name = str.__str__(name)
            if raw_name:
                return f'<{raw_name}>'
        return '<error>'
    if type(rendered) is str:
        return rendered
    return str.__str__(rendered)


def shown(text: object) -> str:
    """Text a bundle, a source tree or the environment chose, safe to print. Printable ASCII is printed as it is;
    anything else as bash's $'...' with C escapes and octal bytes (the escapes `ls -b` prints), so a name cannot
    move the cursor, erase a line or print a line of its own on the operator's terminal."""
    raw = _coerce_exact_str(text)
    if raw.isascii() and raw.isprintable():
        return raw
    escapes = {'\\': '\\\\', "'": "\\'", '\a': '\\a', '\b': '\\b', '\t': '\\t', '\n': '\\n',
               '\v': '\\v', '\f': '\\f', '\r': '\\r'}
    out = []
    for ch in raw:
        if ch in escapes:
            out.append(escapes[ch])
        elif ' ' <= ch <= '~':
            out.append(ch)
        else:  # A file name's undecodable byte arrives as a surrogate escape: print the byte itself.
            out.extend(f'\\{b:03o}' for b in ch.encode('utf-8', 'surrogateescape' if '\udc80' <= ch <= '\udcff'
                                                       else 'surrogatepass'))
    return "$'" + ''.join(out) + "'"


def format_exception(exc: BaseException) -> str:
    """Safely render an exception through shown() even if __str__ raises or returns a str subclass."""
    return shown(exc)


def format_oserror(exc: OSError) -> str:
    """Safely render an OSError via exc.strerror without leaking host paths or crashing on hostile strerror."""
    try:
        detail = exc.strerror
    except Exception:
        detail = None
    if issubclass(type(detail), str):
        raw = str.__str__(detail)
        if raw:
            return shown(raw)
    return shown('I/O error')


def manifest_bytes(version, files, migrations) -> bytes:
    obj = {'format': BUNDLE_FORMAT, 'version': version, 'files': files, 'migrations': migrations}
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True) + '\n').encode('ascii')


def _read(root: Path, rel: str) -> bytes:
    """One read of a bundle regular file, never through any link inside root; a refusal names the bundle-relative path."""
    parts = rel.split('/')
    if not parts or any(part in ('', '.', '..') for part in parts):
        raise ValueError(f'bundle file {shown(rel)} cannot be read')
    dir_fd = None
    try:
        dir_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        for part in parts[:-1]:
            try:
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dir_fd)
            except OSError as exc:
                if exc.errno == errno.ELOOP:
                    raise ValueError(f'bundle path {shown(rel)} is a link') from None
                if exc.errno == errno.ENOTDIR:
                    try:
                        if stat.S_ISLNK(os.lstat(part, dir_fd=dir_fd).st_mode):
                            raise ValueError(f'bundle path {shown(rel)} is a link') from None
                    except OSError:
                        pass
                if exc.errno == errno.ENOENT:
                    raise ValueError(f'bundle file {shown(rel)} is missing') from None
                raise ValueError(f'bundle file {shown(rel)} cannot be read') from None
            os.close(dir_fd)
            dir_fd = next_fd
        try:
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dir_fd)
        except FileNotFoundError:
            raise ValueError(f'bundle file {shown(rel)} is missing') from None
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise ValueError(f'bundle path {shown(rel)} is a link') from None
            raise ValueError(f'bundle file {shown(rel)} cannot be read') from None
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError(f'bundle file {shown(rel)} cannot be read')
            return stream.read()
    except OSError:
        raise ValueError(f'bundle file {shown(rel)} cannot be read') from None
    finally:
        if dir_fd is not None:
            os.close(dir_fd)


def _canonical(data: bytes) -> dict:
    try:
        obj = json.loads(data.decode('ascii'))
        files = [[path, digest] for path, digest in obj['files']]
        migrations = [[version, name, digest] for version, name, digest in obj['migrations']]
        canonical = (manifest_bytes(obj['version'], files, migrations) == data
                     and obj['format'] == BUNDLE_FORMAT
                     and re.fullmatch(RELEASE_VERSION, obj['version'])
                     and [path for path, _ in files] == list(BUNDLE_FILES)
                     and [version for version, _, _ in migrations] == sorted({v for v, _, _ in migrations})
                     and all(re.fullmatch(r'[0-9]{4}_[a-z0-9_]+\.sql', name) and name[:4] == version
                             for version, name, _ in migrations)
                     and all(re.fullmatch(SHA256, entry[-1]) for entry in files + migrations))
    except (UnicodeError, ValueError, TypeError, KeyError, RecursionError):
        canonical = False
    if not canonical:
        raise ValueError('bundle manifest is not canonical')
    return obj


def _exact_tree(root: Path, listed: set) -> None:
    """No link, no unlisted file or directory (__pycache__ included), no listed file absent."""
    seen, queue = set(), ['']
    for rel_dir in queue:
        try:
            with os.scandir(root / rel_dir) as found:
                entries = sorted(found, key=lambda entry: entry.name)
        except OSError:
            raise ValueError(f'bundle path {shown(rel_dir or ".")} cannot be read') from None
        if not entries and rel_dir not in BUNDLE_DIRS:
            raise ValueError(f'bundle holds an unlisted path {shown(rel_dir)}')
        for entry in entries:
            rel = f'{rel_dir}/{entry.name}' if rel_dir else entry.name
            if entry.is_symlink():
                raise ValueError(f'bundle path {shown(rel)} is a link')
            if entry.is_dir(follow_symlinks=False):
                queue.append(rel)
            elif rel in listed and entry.is_file(follow_symlinks=False):
                seen.add(rel)
            else:
                raise ValueError(f'bundle holds an unlisted path {shown(rel)}')
    for rel in sorted(listed - seen):
        raise ValueError(f'bundle file {shown(rel)} is missing')


def _manifest_present(path: Path | str, *, dir_fd: int | None = None) -> bool:
    """Fail-closed lstat check for RELEASE_MANIFEST.json.

    Returns False ONLY on ENOENT or ENOTDIR; ENAMETOOLONG, EACCES, ELOOP, and
    any other OSError refuse loudly rather than silently claiming absence.
    """
    try:
        if dir_fd is None:
            os.lstat(path)
        else:
            os.lstat(path, dir_fd=dir_fd)
        return True
    except OSError as exc:
        if exc.errno in (errno.ENOENT, errno.ENOTDIR):
            return False
        raise ValueError('release manifest presence could not be verified') from None


def _manifest_present_at_root(root: Path | str) -> bool:
    """Fail-closed dir_fd-anchored check for RELEASE_MANIFEST.json directly inside root."""
    dfd = None
    try:
        try:
            dfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        except OSError as exc:
            if exc.errno in (errno.ENOENT, errno.ENOTDIR):
                return False
            raise ValueError('release manifest presence could not be verified') from None
        return _manifest_present(MANIFEST, dir_fd=dfd)
    finally:
        if dfd is not None:
            os.close(dfd)


def _stat_dir(path: Path | str, *, dir_fd: int | None = None, label: str) -> os.stat_result:
    """Stat a directory fail-closed without echoing host paths."""
    try:
        st = os.stat(path) if dir_fd is None else os.stat(path, dir_fd=dir_fd)
    except OSError:
        raise ValueError(f'{label} cannot be resolved') from None
    if not stat.S_ISDIR(st.st_mode):
        raise ValueError(f'{label} cannot be resolved')
    return st


def _validate_path_str(value: Path | str, *, error_msg: str) -> str:
    try:
        raw = os.fspath(value)
    except Exception:
        raise ValueError(error_msg) from None
    if type(raw) is not str or not raw or '\x00' in raw:
        raise ValueError(error_msg)
    return raw


_FOREIGN_BUNDLE_REFUSAL = (
    "MIGRATIONS_DIR points to a release bundle; "
    "run that bundle's own infra/migrate.sh with RELEASE_BUNDLE set"
)


def _check_not_foreign_bundle_candidates(runner_stat: os.stat_result, view: Path) -> None:
    seen: set[Path] = set()
    for candidate in (view, view.parent, view.parent.parent):
        if candidate in seen:
            continue
        seen.add(candidate)
        if not _manifest_present(candidate / MANIFEST):
            continue
        try:
            candidate_stat = os.stat(candidate)
        except OSError:
            candidate_stat = None
        if candidate_stat is None or not os.path.samestat(candidate_stat, runner_stat):
            raise ValueError(_FOREIGN_BUNDLE_REFUSAL)


def _check_not_foreign_bundle_lexical(runner_stat: os.stat_result, raw: str) -> None:
    """Pre-open lexical check catching paths inside a foreign bundle (even if symlinked outward)."""
    try:
        lexical = Path(os.path.abspath(raw))
    except OSError:
        raise ValueError('migration directory cannot be opened') from None
    _check_not_foreign_bundle_candidates(runner_stat, lexical)


def _check_not_foreign_bundle_fd(runner_stat: os.stat_result, dfd: int) -> None:
    """Verify an already-open migration directory fd does not sit inside a foreign release bundle."""
    for rel_dir, rel_manifest in (
        ('.', MANIFEST),
        ('..', '../' + MANIFEST),
        ('../..', '../../' + MANIFEST),
    ):
        if not _manifest_present(rel_manifest, dir_fd=dfd):
            continue
        try:
            candidate_stat = os.stat(rel_dir, dir_fd=dfd)
        except OSError:
            candidate_stat = None
        if candidate_stat is None or not os.path.samestat(candidate_stat, runner_stat):
            raise ValueError(_FOREIGN_BUNDLE_REFUSAL)


def _check_not_foreign_bundle(runner_root: Path | str, migrations_dir: Path | str) -> tuple[Path, Path]:
    """Refuse before connecting when MIGRATIONS_DIR sits inside another release bundle."""
    raw_root = _validate_path_str(runner_root, error_msg='runner root cannot be resolved')
    runner_stat = _stat_dir(raw_root, label='runner root')
    raw_migs = _validate_path_str(migrations_dir, error_msg='migration directory cannot be opened')
    _check_not_foreign_bundle_lexical(runner_stat, raw_migs)
    dfd = None
    try:
        try:
            dfd = os.open(raw_migs, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        except OSError as exc:
            if exc.errno in (errno.ENOENT, errno.ENOTDIR):
                try:
                    resolved = Path(os.path.realpath(raw_migs))
                except OSError:
                    raise ValueError('migration directory cannot be opened') from None
                _check_not_foreign_bundle_candidates(runner_stat, resolved)
                return Path(raw_root), Path(raw_migs)
            raise ValueError('migration directory cannot be opened') from None
        _check_not_foreign_bundle_fd(runner_stat, dfd)
    finally:
        if dfd is not None:
            os.close(dfd)
    return Path(raw_root), Path(raw_migs)


def _capture_unbundled(runner_root: Path | str, migrations_dir: Path | str) -> list[Migration]:
    """Open migrations_dir once, verify via dir_fd that it is not in a foreign bundle, and capture from that fd."""
    raw_root = _validate_path_str(runner_root, error_msg='runner root cannot be resolved')
    runner_stat = _stat_dir(raw_root, label='runner root')
    raw_migs = _validate_path_str(migrations_dir, error_msg='migration directory cannot be opened')
    _check_not_foreign_bundle_lexical(runner_stat, raw_migs)
    dfd = None
    try:
        try:
            dfd = os.open(raw_migs, os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        except OSError:
            raise ValueError('migration directory cannot be opened') from None
        _check_not_foreign_bundle_fd(runner_stat, dfd)
        return _capture_fd(dfd)
    finally:
        if dfd is not None:
            os.close(dfd)


def check_release(root: Path, named, migrations_dir: Path) -> CheckedRelease:
    """Refuse, before anything connects, a bundle that is not exactly the named release.

    -> CheckedRelease(version, manifest sha256, captured corpus, verified bundle files).
    Every file is read once via _read(); neither migrations nor bootstrap files are reopened.
    """
    root, migrations_dir = _check_not_foreign_bundle(root, migrations_dir)
    if named is None:
        raise ValueError('a release bundle is present; name it in RELEASE_BUNDLE as <version>@<manifest sha256>')
    if not _manifest_present_at_root(root):
        raise ValueError('RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root')
    if type(named) is not str:
        raise ValueError('RELEASE_BUNDLE must be <version>@<64 lowercase hex digits>')
    match = re.fullmatch(f'({RELEASE_VERSION})@({SHA256})', named)
    if not match:  # Nothing is read and nothing named is echoed before this passes.
        raise ValueError('RELEASE_BUNDLE must be <version>@<64 lowercase hex digits>')
    version, sha = match.groups()
    data = _read(root, MANIFEST)
    found = hashlib.sha256(data).hexdigest()
    if found != sha:
        raise ValueError(f'bundle manifest digest {found} is not the named {sha}')
    obj = _canonical(data)
    if obj['version'] != version:
        raise ValueError(f"bundle version {shown(obj['version'])} is not the named release {shown(version)}")
    _exact_tree(root, {MANIFEST, *BUNDLE_FILES, *('db/migrations/' + m[1] for m in obj['migrations'])})
    verified_files: dict[str, bytes] = {}
    for rel, digest in obj['files']:
        body = _read(root, rel)
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(f'bundle file {shown(rel)} differs from its manifest digest')
        verified_files[rel] = body
    try:
        same_dir = os.path.samefile(migrations_dir, root / 'db/migrations')
    except OSError:
        same_dir = False
    if not same_dir:
        raise ValueError("MIGRATIONS_DIR is not the bundle's own corpus")
    raw_migrations: list[tuple[str, bytes]] = []
    for _, name, digest in obj['migrations']:  # Before lexing: an edit is named, whatever it breaks.
        body = _read(root, 'db/migrations/' + name)
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(f'bundle migrations differ from the manifest (changed: {shown(name)})')
        raw_migrations.append((name, body))
    try:
        captured = capture_sources(raw_migrations)
    except (ValueError, OSError, UnicodeError) as exc:
        raise ValueError(format_exception(exc)) from None
    listed = {m[0]: (m[1], m[2]) for m in obj['migrations']}
    read = {m.version: (m.name, m.sha) for m in captured}
    differ = [(word, sorted(names)) for word, names in (
        ('missing', [listed[v][0] for v in listed if v not in read]),
        ('extra', [read[v][0] for v in read if v not in listed]),
        ('changed', [read[v][0] for v in read if v in listed and read[v] != listed[v]])) if names]
    if differ:
        raise ValueError('bundle migrations differ from the manifest ('
                         + '; '.join(f"{word}: {', '.join(map(shown, names))}" for word, names in differ) + ')')
    corpus = CapturedCorpus(captured, verified_files)
    return CheckedRelease(version, sha, corpus)


# Standard libpq connection parameter -> PG* environment variable mapping so
# psql connects via environment variables without exposing the DSN in argv.
_DSN_PARAM_TO_ENV = MappingProxyType({
    'host': 'PGHOST',
    'hostaddr': 'PGHOSTADDR',
    'port': 'PGPORT',
    'dbname': 'PGDATABASE',
    'user': 'PGUSER',
    'password': 'PGPASSWORD',
    'passfile': 'PGPASSFILE',
    'require_auth': 'PGREQUIREAUTH',
    'channel_binding': 'PGCHANNELBINDING',
    'service': 'PGSERVICE',
    'options': 'PGOPTIONS',
    'application_name': 'PGAPPNAME',
    'sslmode': 'PGSSLMODE',
    'sslcompression': 'PGSSLCOMPRESSION',
    'sslcert': 'PGSSLCERT',
    'sslkey': 'PGSSLKEY',
    'sslrootcert': 'PGSSLROOTCERT',
    'sslcrl': 'PGSSLCRL',
    'sslcrldir': 'PGSSLCRLDIR',
    'sslsni': 'PGSSLSNI',
    'requirepeer': 'PGREQUIREPEER',
    'ssl_min_protocol_version': 'PGSSLMINPROTOCOLVERSION',
    'ssl_max_protocol_version': 'PGSSLMAXPROTOCOLVERSION',
    'gssencmode': 'PGGSSENCMODE',
    'krbsrvname': 'PGKRBSRVNAME',
    'gsslib': 'PGGSSLIB',
    'gssdelegation': 'PGGSSDELEGATION',
    'connect_timeout': 'PGCONNECT_TIMEOUT',
    'client_encoding': 'PGCLIENTENCODING',
    'target_session_attrs': 'PGTARGETSESSIONATTRS',
    'load_balance_hosts': 'PGLOADBALANCEHOSTS',
    'sslnegotiation': 'PGSSLNEGOTIATION',
})

# Strictly TLS-strengthening vs known weak ambient allowlists for fail-closed PG* scrubbing.
_STRICT_AMBIENT_SSLMODES = frozenset({'require', 'verify-ca', 'verify-full'})
_WEAK_AMBIENT_SSLMODES = frozenset({'disable', 'allow', 'prefer'})
_VALID_SSLMODES = _STRICT_AMBIENT_SSLMODES | _WEAK_AMBIENT_SSLMODES
_STRICT_AMBIENT_TLS_VERSIONS = frozenset({'TLSv1.2', 'TLSv1.3'})
_WEAK_AMBIENT_TLS_VERSIONS = frozenset({'TLSv1', 'TLSv1.1'})
_VALID_TLS_VERSIONS = _STRICT_AMBIENT_TLS_VERSIONS | _WEAK_AMBIENT_TLS_VERSIONS
_TLS_VERSION_RANK = MappingProxyType({'TLSv1': 0, 'TLSv1.1': 1, 'TLSv1.2': 2, 'TLSv1.3': 3})
_WEAK_AMBIENT_CHANNELBINDING = frozenset({'disable', 'prefer'})
_VALID_CHANNELBINDING = frozenset({'require'}) | _WEAK_AMBIENT_CHANNELBINDING
_KNOWN_REQUIREAUTH_METHODS = frozenset({'none', 'password', 'md5', 'scram-sha-256', 'gss', 'sspi', 'oauth'})
_STRICT_AMBIENT_REQUIREAUTH = frozenset({'scram-sha-256', 'gss', 'sspi'})
_NONEMPTY_PATH_PARAMS = frozenset({'passfile', 'sslcert', 'sslkey', 'sslcrl', 'sslcrldir'})
_NONEMPTY_TEXT_PARAMS = frozenset({'user', 'gsslib', 'krbsrvname', 'requirepeer', 'options', 'service'})
_VALID_CLIENT_ENCODINGS = frozenset({'UTF8', 'UTF-8', 'utf8', 'utf-8'})
_VALID_SSLNEGOTIATION = frozenset({'postgres', 'direct'})
_VALID_GSSENCMODE = frozenset({'disable', 'prefer', 'require'})
_VALID_BINARY_FLAGS = frozenset({'0', '1'})
_VALID_TARGET_SESSION_ATTRS = frozenset({
    'any', 'read-write', 'read-only', 'primary', 'standby', 'prefer-standby',
})
_VALID_LOAD_BALANCE_HOSTS = frozenset({'disable', 'random'})
_HEX_DIGITS = frozenset('0123456789abcdefABCDEF')
_IPV6_ZONE_RE = re.compile(r'^[A-Za-z0-9._-]+$')


def _has_ascii_control(text: str, *, allow_tab: bool = False) -> bool:
    return any((ord(ch) < 32 and not (allow_tab and ch == '\t')) or ord(ch) == 127 for ch in text)


def _strict_unquote(raw: str) -> str:
    """Strict RFC 3986 percent-decoding with UTF-8 errors='strict' and control-char rejection."""
    if '%' not in raw:
        if _has_ascii_control(raw):
            raise ValueError('SPINE_MIGRATE_DATABASE_URL parameter value must not contain control characters')
        return raw
    out = bytearray()
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch == '%':
            if i + 2 >= n or raw[i + 1] not in _HEX_DIGITS or raw[i + 2] not in _HEX_DIGITS:
                raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid percent-escape')
            out.append(int(raw[i + 1:i + 3], 16))
            i += 3
        else:
            try:
                out.extend(ch.encode('utf-8', errors='strict'))
            except UnicodeEncodeError:
                raise ValueError('SPINE_MIGRATE_DATABASE_URL has invalid UTF-8 encoding') from None
            i += 1
    try:
        decoded = out.decode('utf-8', errors='strict')
    except UnicodeDecodeError:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL has invalid UTF-8 percent-encoding') from None
    if _has_ascii_control(decoded):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL parameter value must not contain control characters')
    return decoded


def _validate_single_port(port_str: str) -> None:
    if (
        type(port_str) is not str
        or not (1 <= len(port_str) <= 5)
        or port_str.startswith('0')
        or not port_str.isascii()
        or not port_str.isdigit()
    ):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
    if not (1 <= int(port_str) <= 65535):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')


def _validate_port_param(raw: str, host_count: int) -> None:
    parts = raw.split(',')
    if not any(parts):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
    if host_count <= 1:
        if len(parts) != 1:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
        _validate_single_port(parts[0])
        return
    if len(parts) not in (1, host_count):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
    for part in parts:
        if part != '':
            _validate_single_port(part)


def _validate_host_entry(entry: str) -> None:
    """Validate one decoded host entry from ?host= or conninfo host=."""
    if not entry or any(ch.isspace() for ch in entry) or _has_ascii_control(entry) or ',' in entry:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
    if entry.startswith('/'):
        return
    if '[' in entry or ']' in entry:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
    if '%' in entry:
        addr, zone = entry.split('%', 1)
        if not zone or not _IPV6_ZONE_RE.fullmatch(zone):
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
        try:
            ipaddress.IPv6Address(addr)
        except ValueError:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host') from None
    elif ':' in entry:
        try:
            ipaddress.IPv6Address(entry)
        except ValueError:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host') from None


def _validate_hostaddr_entry(entry: str) -> None:
    if not entry:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr')
    if '%' in entry:
        addr, zone = entry.split('%', 1)
        if not zone or not _IPV6_ZONE_RE.fullmatch(zone):
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr')
        try:
            ipaddress.IPv6Address(addr)
        except ValueError:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr') from None
    else:
        try:
            ipaddress.ip_address(entry)
        except ValueError:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr') from None


def _validate_sslmode(value: str, *, source: str) -> None:
    if type(value) is not str or value not in _VALID_SSLMODES:
        raise ValueError(f'{source} has an unrecognized value')


def _validate_sslrootcert(value: str, *, source: str) -> None:
    if type(value) is not str:
        raise ValueError(f'{source} has an invalid value')
    try:
        value.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise ValueError(f'{source} has invalid UTF-8 encoding') from None
    stripped = value.strip()
    if not stripped or value != stripped or _has_ascii_control(value):
        raise ValueError(f'{source} has an invalid value')


def _validate_channel_binding(value: str, *, source: str) -> None:
    if type(value) is not str or value not in _VALID_CHANNELBINDING:
        raise ValueError(f'{source} has an unrecognized value')


def _validate_require_auth(value: str, *, source: str) -> list[str]:
    if type(value) is not str or not value or any(ch.isspace() for ch in value) or _has_ascii_control(value):
        raise ValueError(f'{source} has an invalid value')
    tokens = value.split(',')
    seen_methods: set[str] = set()
    has_pos = False
    has_neg = False
    for tok in tokens:
        if not tok:
            raise ValueError(f'{source} has an invalid value')
        if tok.startswith('!'):
            has_neg = True
            method = tok[1:]
        else:
            has_pos = True
            method = tok
        if method not in _KNOWN_REQUIREAUTH_METHODS:
            raise ValueError(f'{source} has an unrecognized method')
        if method in seen_methods:
            raise ValueError(f'{source} has a duplicate method')
        seen_methods.add(method)
    if has_pos and has_neg:
        raise ValueError(f'{source} cannot mix positive and negated methods')
    return tokens


def _validate_ssl_min_protocol_version(value: str, *, source: str) -> None:
    if type(value) is not str or value not in _VALID_TLS_VERSIONS:
        raise ValueError(f'{source} has an unrecognized value')


def _validate_ssl_max_protocol_version(value: str, *, source: str) -> None:
    if type(value) is not str or value not in _STRICT_AMBIENT_TLS_VERSIONS:
        raise ValueError(f'{source} has an unrecognized or unsupported value')


def _validate_nonempty_path(value: str, *, source: str) -> None:
    if type(value) is not str:
        raise ValueError(f'{source} has an invalid value')
    try:
        value.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise ValueError(f'{source} has invalid UTF-8 encoding') from None
    stripped = value.strip()
    if not stripped or value != stripped or _has_ascii_control(value):
        raise ValueError(f'{source} has an invalid value')


_MAX_CONNECT_TIMEOUT = (1 << 31) - 1


def _validate_connect_timeout(value: str, *, source: str) -> None:
    if (
        type(value) is not str
        or not (1 <= len(value) <= 10)
        or (len(value) > 1 and value.startswith('0'))
        or not value.isascii()
        or not value.isdigit()
    ):
        raise ValueError(f'{source} has an invalid value')
    if int(value) > _MAX_CONNECT_TIMEOUT:
        raise ValueError(f'{source} has an invalid value')


def _set_param(params: dict[str, str], seen_keys: set[str], key: str, value: str) -> None:
    if type(key) is not str or type(value) is not str:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid parameter')
    if key in seen_keys:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains a duplicate parameter')
    if key not in _DSN_PARAM_TO_ENV:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an unsupported parameter')
    if _has_ascii_control(value):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL parameter value must not contain control characters')
    if key == 'host':
        if not value:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
    elif key == 'hostaddr':
        if not value:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr')
    elif key == 'port':
        if not value:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
    elif key == 'dbname':
        stripped_db = value.strip()
        if not stripped_db:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid dbname')
    elif key in _NONEMPTY_TEXT_PARAMS:
        stripped_text = value.strip()
        if not stripped_text:
            raise ValueError(f'SPINE_MIGRATE_DATABASE_URL {key} must not be empty')
    elif key == 'sslmode':
        _validate_sslmode(value, source='SPINE_MIGRATE_DATABASE_URL sslmode')
    elif key == 'sslrootcert':
        _validate_sslrootcert(value, source='SPINE_MIGRATE_DATABASE_URL sslrootcert')
    elif key == 'channel_binding':
        _validate_channel_binding(value, source='SPINE_MIGRATE_DATABASE_URL channel_binding')
    elif key == 'require_auth':
        _validate_require_auth(value, source='SPINE_MIGRATE_DATABASE_URL require_auth')
    elif key == 'ssl_min_protocol_version':
        _validate_ssl_min_protocol_version(
            value, source='SPINE_MIGRATE_DATABASE_URL ssl_min_protocol_version'
        )
    elif key == 'ssl_max_protocol_version':
        _validate_ssl_max_protocol_version(
            value, source='SPINE_MIGRATE_DATABASE_URL ssl_max_protocol_version'
        )
    elif key in _NONEMPTY_PATH_PARAMS:
        _validate_nonempty_path(value, source=f'SPINE_MIGRATE_DATABASE_URL {key}')
    elif key == 'sslnegotiation':
        if value not in _VALID_SSLNEGOTIATION:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL sslnegotiation has an unrecognized value')
    elif key == 'gssencmode':
        if value not in _VALID_GSSENCMODE:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL gssencmode has an unrecognized value')
    elif key == 'sslsni':
        if value not in _VALID_BINARY_FLAGS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL sslsni has an invalid value')
    elif key == 'sslcompression':
        if value not in _VALID_BINARY_FLAGS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL sslcompression has an invalid value')
    elif key == 'gssdelegation':
        if value not in _VALID_BINARY_FLAGS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL gssdelegation has an invalid value')
    elif key == 'client_encoding':
        if value not in _VALID_CLIENT_ENCODINGS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL client_encoding must be UTF8')
    elif key == 'connect_timeout':
        _validate_connect_timeout(value, source='SPINE_MIGRATE_DATABASE_URL connect_timeout')
    elif key == 'target_session_attrs':
        if value not in _VALID_TARGET_SESSION_ATTRS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL target_session_attrs has an unrecognized value')
    elif key == 'load_balance_hosts':
        if value not in _VALID_LOAD_BALANCE_HOSTS:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL load_balance_hosts has an unrecognized value')
    seen_keys.add(key)
    params[key] = value


def _get_ambient_str(environ: Mapping[str, str], key: str) -> str | None:
    try:
        val = environ.get(key, _MISSING)
    except Exception:
        raise ValueError(f'ambient {key} cannot be read from environment') from None
    if val is _MISSING:
        return None
    if type(val) is not str:
        raise ValueError(f'ambient {key} must be a string')
    return val if val else None


def _snapshot_ambient_tls(environ: Mapping[str, str]) -> dict[str, str]:
    """Capture strictly TLS-strengthening ambient PG* settings; fail closed on malformed/unrecognized values."""
    if not isinstance(environ, Mapping):
        raise ValueError('environment must be a mapping')
    preserved: dict[str, str] = {}

    sslmode = _get_ambient_str(environ, 'PGSSLMODE')
    if sslmode is not None:
        _validate_sslmode(sslmode, source='ambient PGSSLMODE')
        if sslmode in _STRICT_AMBIENT_SSLMODES:
            preserved['PGSSLMODE'] = sslmode

    rootcert = _get_ambient_str(environ, 'PGSSLROOTCERT')
    if rootcert is not None:
        _validate_sslrootcert(rootcert, source='ambient PGSSLROOTCERT')
        preserved['PGSSLROOTCERT'] = rootcert

    channel_binding = _get_ambient_str(environ, 'PGCHANNELBINDING')
    if channel_binding is not None:
        _validate_channel_binding(channel_binding, source='ambient PGCHANNELBINDING')
        if channel_binding == 'require':
            preserved['PGCHANNELBINDING'] = 'require'

    require_auth = _get_ambient_str(environ, 'PGREQUIREAUTH')
    if require_auth is not None:
        tokens = _validate_require_auth(require_auth, source='ambient PGREQUIREAUTH')
        if all(tok in _STRICT_AMBIENT_REQUIREAUTH for tok in tokens):
            preserved['PGREQUIREAUTH'] = require_auth

    min_tls = _get_ambient_str(environ, 'PGSSLMINPROTOCOLVERSION')
    if min_tls is not None:
        _validate_ssl_min_protocol_version(min_tls, source='ambient PGSSLMINPROTOCOLVERSION')
        if min_tls in _STRICT_AMBIENT_TLS_VERSIONS:
            preserved['PGSSLMINPROTOCOLVERSION'] = min_tls

    return preserved


def dsn_env(dsn: str) -> dict[str, str]:
    """Validate SPINE_MIGRATE_DATABASE_URL and convert it to libpq PG* env vars.

    Refuses flag-like values (leading '-'), control characters, surrogates, bare
    non-DSN strings, duplicate/colliding keys, malformed URIs/conninfo, and
    unsupported parameters before psql starts. Error messages are static and
    never echo DSN substrings or secrets.
    """
    if type(dsn) is not str or not dsn:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must be a non-empty DSN without surrounding whitespace')
    stripped_dsn = dsn.strip()
    if dsn != stripped_dsn:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must be a non-empty DSN without surrounding whitespace')
    try:
        dsn.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL has invalid UTF-8 encoding') from None
    if dsn.startswith('-'):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must not begin with "-"')
    if _has_ascii_control(dsn, allow_tab=True):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must not contain control characters')

    params: dict[str, str] = {}
    seen_keys: set[str] = set()
    if dsn.startswith(('postgresql://', 'postgres://')):
        if '\t' in dsn:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL must not contain control characters')
        rest = dsn.split('://', 1)[1]
        if '#' in rest:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL must not contain a URI fragment')
        if '?' in rest:
            authority_path, query = rest.split('?', 1)
        else:
            authority_path, query = rest, ''
        if '/' in authority_path:
            netloc, raw_path = authority_path.split('/', 1)
        else:
            netloc, raw_path = authority_path, ''
        if netloc.count('@') > 1:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unescaped "@" in authority')
        if '@' in netloc:
            userinfo, hostport = netloc.split('@', 1)
            if ':' in userinfo:
                raw_user, raw_password = userinfo.split(':', 1)
                if raw_user:
                    _set_param(params, seen_keys, 'user', _strict_unquote(raw_user))
                else:
                    seen_keys.add('user')
                if raw_password:
                    _set_param(params, seen_keys, 'password', _strict_unquote(raw_password))
                else:
                    seen_keys.add('password')
            elif userinfo:
                _set_param(params, seen_keys, 'user', _strict_unquote(userinfo))
        else:
            hostport = netloc
        if hostport:
            entries = hostport.split(',')
            hosts, ports = [], []
            for entry in entries:
                if not entry:
                    raise ValueError('SPINE_MIGRATE_DATABASE_URL has an empty host entry')
                if entry.startswith('['):
                    end = entry.find(']')
                    if end < 0:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unterminated IPv6 host')
                    raw_host = entry[1:end]
                    if not raw_host:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an empty IPv6 host')
                    if '%' in raw_host:
                        pct = raw_host.find('%')
                        if raw_host[pct:pct + 3] != '%25':
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid IPv6 zone escape')
                        raw_addr = raw_host[:pct]
                        raw_zone = raw_host[pct + 3:]
                        if not raw_zone:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an empty IPv6 zone')
                        try:
                            ipaddress.IPv6Address(raw_addr)
                        except ValueError:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid IPv6 host') from None
                        zone = _strict_unquote(raw_zone)
                        if not _IPV6_ZONE_RE.fullmatch(zone):
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid IPv6 zone')
                        host = f'{raw_addr}%{zone}'
                    else:
                        try:
                            ipaddress.IPv6Address(raw_host)
                        except ValueError:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid IPv6 host') from None
                        host = raw_host
                    rest_hp = entry[end + 1:]
                    if rest_hp == '':
                        port = ''
                    elif rest_hp.startswith(':'):
                        port = _strict_unquote(rest_hp[1:])
                        _validate_single_port(port)
                    else:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid IPv6 host:port')
                else:
                    if '[' in entry or ']' in entry:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid bracketed host')
                    colon_count = entry.count(':')
                    if colon_count > 1:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host:port')
                    if colon_count == 1:
                        raw_host, raw_port = entry.split(':', 1)
                        host = _strict_unquote(raw_host)
                        port = _strict_unquote(raw_port)
                        _validate_single_port(port)
                    else:
                        host = _strict_unquote(entry)
                        port = ''
                    if host:
                        _validate_host_entry(host)
                if len(entries) > 1 and not host:
                    raise ValueError('SPINE_MIGRATE_DATABASE_URL has an empty host in multi-host authority')
                hosts.append(host)
                ports.append(port)
            if any(hosts):
                _set_param(params, seen_keys, 'host', ','.join(hosts))
            if any(ports):
                _set_param(params, seen_keys, 'port', ','.join(ports))
        if raw_path:
            dbname = _strict_unquote(raw_path)
            stripped_dbname = dbname.strip()
            if not stripped_dbname:
                raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid dbname')
            _set_param(params, seen_keys, 'dbname', dbname)
        if query:
            for pair in query.split('&'):
                if not pair or pair.count('=') != 1:
                    raise ValueError('SPINE_MIGRATE_DATABASE_URL has a malformed URI query')
                raw_key, raw_val = pair.split('=', 1)
                key = _strict_unquote(raw_key)
                if key == 'host':
                    if not raw_val:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
                    decoded_hosts = []
                    for raw_entry in raw_val.split(','):
                        decoded_entry = _strict_unquote(raw_entry)
                        _validate_host_entry(decoded_entry)
                        decoded_hosts.append(decoded_entry)
                    _set_param(params, seen_keys, 'host', ','.join(decoded_hosts))
                elif key == 'hostaddr':
                    if not raw_val:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr')
                    decoded_addrs = []
                    for raw_entry in raw_val.split(','):
                        decoded_entry = _strict_unquote(raw_entry)
                        if ',' in decoded_entry:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid hostaddr')
                        _validate_hostaddr_entry(decoded_entry)
                        decoded_addrs.append(decoded_entry)
                    _set_param(params, seen_keys, 'hostaddr', ','.join(decoded_addrs))
                elif key == 'port':
                    if not raw_val:
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
                    decoded_ports = []
                    for raw_entry in raw_val.split(','):
                        decoded_entry = _strict_unquote(raw_entry)
                        if ',' in decoded_entry:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid port')
                        if decoded_entry != '':
                            _validate_single_port(decoded_entry)
                        decoded_ports.append(decoded_entry)
                    _set_param(params, seen_keys, 'port', ','.join(decoded_ports))
                else:
                    value = _strict_unquote(raw_val)
                    _set_param(params, seen_keys, key, value)
    elif '=' in dsn:
        i, n = 0, len(dsn)
        while i < n:
            while i < n and dsn[i] in ' \t':
                i += 1
            if i >= n:
                break
            key_start = i
            while i < n and (dsn[i].isalnum() or dsn[i] == '_'):
                i += 1
            key = dsn[key_start:i]
            if not key or not (key[0].isalpha() or key[0] == '_'):
                raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid conninfo parameter name')
            while i < n and dsn[i] in ' \t':
                i += 1
            if i >= n or dsn[i] != '=':
                raise ValueError('SPINE_MIGRATE_DATABASE_URL has a malformed conninfo entry')
            i += 1
            while i < n and dsn[i] in ' \t':
                i += 1
            if i < n and dsn[i] == "'":
                i += 1
                buf = []
                while i < n:
                    ch = dsn[i]
                    if ch == '\\':
                        i += 1
                        if i >= n:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unterminated escape')
                        buf.append(dsn[i])
                    elif ch == "'":
                        i += 1
                        break
                    else:
                        buf.append(ch)
                    i += 1
                else:
                    raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unterminated quoted value')
                if i < n and dsn[i] not in ' \t':
                    raise ValueError('SPINE_MIGRATE_DATABASE_URL has trailing characters after quoted value')
                value = ''.join(buf)
            else:
                buf = []
                while i < n and dsn[i] not in ' \t':
                    ch = dsn[i]
                    if ch == '\\':
                        i += 1
                        if i >= n:
                            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unterminated escape')
                        buf.append(dsn[i])
                    elif ch == "'":
                        raise ValueError('SPINE_MIGRATE_DATABASE_URL has an unexpected quote in value')
                    else:
                        buf.append(ch)
                    i += 1
                value = ''.join(buf)
            _set_param(params, seen_keys, key, value)
            if key == 'host':
                for host_entry in value.split(','):
                    _validate_host_entry(host_entry)
    else:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must be a postgresql:// URI or key=value conninfo')

    if not params:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must include connection parameters')
    dbname_stripped = params.get('dbname', '').strip()
    if 'dbname' in params and not dbname_stripped:
        raise ValueError('SPINE_MIGRATE_DATABASE_URL contains an invalid dbname')
    if not (params.get('host') or params.get('hostaddr') or dbname_stripped):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL must specify a non-empty host or dbname')
    host_parts: list[str] = []
    if 'host' in params:
        host_parts = params['host'].split(',')
        if any(not h or any(ch.isspace() for ch in h) for h in host_parts):
            raise ValueError('SPINE_MIGRATE_DATABASE_URL has an invalid host')
    hostaddr_parts: list[str] = []
    if 'hostaddr' in params:
        hostaddr_parts = params['hostaddr'].split(',')
        for addr_entry in hostaddr_parts:
            _validate_hostaddr_entry(addr_entry)
    if host_parts and hostaddr_parts and len(host_parts) != len(hostaddr_parts):
        raise ValueError('SPINE_MIGRATE_DATABASE_URL has mismatched host and hostaddr counts')
    host_count = len(host_parts) or len(hostaddr_parts) or 1
    if 'port' in params:
        _validate_port_param(params['port'], host_count)
    if 'ssl_min_protocol_version' in params and 'ssl_max_protocol_version' in params:
        if _TLS_VERSION_RANK[params['ssl_min_protocol_version']] > _TLS_VERSION_RANK[params['ssl_max_protocol_version']]:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL ssl_min_protocol_version exceeds ssl_max_protocol_version')
    if params.get('sslnegotiation') == 'direct' and 'sslmode' in params:
        if params['sslmode'] not in _STRICT_AMBIENT_SSLMODES:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL sslnegotiation=direct requires a strict sslmode')

    return {_DSN_PARAM_TO_ENV[key]: value for key, value in params.items()}


def prepare_pg_env(dsn: str, environ: Mapping[str, str]) -> dict[str, str]:
    """Validate DSN and merge strictly TLS-strengthening ambient PG* settings fail-closed."""
    pg_env = dsn_env(dsn)
    ambient_tls = _snapshot_ambient_tls(environ)
    merged = dict(pg_env)
    for key, value in ambient_tls.items():
        if not merged.get(key):
            merged[key] = value
    min_ver = merged.get('PGSSLMINPROTOCOLVERSION')
    max_ver = merged.get('PGSSLMAXPROTOCOLVERSION')
    if min_ver and max_ver:
        if (
            type(min_ver) is not str
            or type(max_ver) is not str
            or min_ver not in _TLS_VERSION_RANK
            or max_ver not in _TLS_VERSION_RANK
        ):
            raise ValueError('SPINE_MIGRATE_DATABASE_URL TLS protocol version is invalid')
        if _TLS_VERSION_RANK[min_ver] > _TLS_VERSION_RANK[max_ver]:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL ssl_min_protocol_version exceeds ssl_max_protocol_version')
    if merged.get('PGSSLNEGOTIATION') == 'direct':
        sslmode = merged.get('PGSSLMODE')
        if type(sslmode) is not str or sslmode not in _STRICT_AMBIENT_SSLMODES:
            raise ValueError('SPINE_MIGRATE_DATABASE_URL sslnegotiation=direct requires a strict sslmode')
    merged['PGCLIENTENCODING'] = 'UTF8'
    return merged


def main() -> int:
    gate = os.environ.get('RUN_GATED_MIGRATE')
    if type(gate) is not str or gate != 'I-AM-THE-GATED-RELEASE-STEP':
        raise ValueError('explicit gated release word is required')
    dsn = os.environ.get('SPINE_MIGRATE_DATABASE_URL')
    if not dsn: raise ValueError('SPINE_MIGRATE_DATABASE_URL is required')
    merged_pg_env = prepare_pg_env(dsn, os.environ)
    root = Path(__file__).resolve().parents[1]
    if len(sys.argv) < 2 or type(sys.argv[1]) is not str or not sys.argv[1] or '\x00' in sys.argv[1]:
        raise ValueError('migration directory cannot be opened')
    migrations_dir = Path(sys.argv[1])
    named = os.environ.get('RELEASE_BUNDLE')
    has_runner_manifest = _manifest_present_at_root(root)
    bundle = None
    if named is not None or has_runner_manifest:
        bundle = check_release(root, named, migrations_dir)
        migrations = bundle.migrations
        payload = script(migrations, bundle_files=bundle.files)
    else:
        migrations = _capture_unbundled(root, migrations_dir)
        payload = script(migrations)
    # Pass connection parameters strictly via libpq PG* environment variables
    # (never via psql argv) so credentials never appear in process listings and
    # DSN values can never be parsed as psql CLI flags. Scrub all ambient PG*
    # variables fail-closed, preserving only strictly TLS-strengthening ambient
    # settings when the DSN omits them.
    for key in list(os.environ):
        if key.startswith('PG'):
            os.environ.pop(key, None)
    os.environ.update(merged_pg_env)
    os.environ.pop('SPINE_MIGRATE_DATABASE_URL', None)
    print(f'migrate: captured {len(migrations)} migration files before connecting',flush=True)
    if bundle:
        version, sha = shown(bundle[0]), bundle[1]
        print(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet', flush=True)
        # After the final verify: ON_ERROR_STOP prints it only when that verify passed.
        payload += f'\\echo migrate: bundle {version} manifest {sha} matches the verified ledger\n'.encode()
    # No producer subprocess or process-substitution status to lose. exec makes
    # psql's status/signals the outer command's status. Anonymous temporary file
    # holds the complete captured script; psql never reopens migration paths.
    with tempfile.TemporaryFile() as stream:
        stream.write(payload); stream.seek(0)
        os.dup2(stream.fileno(),0)
        os.execvp('psql',['psql','-X','-w','-v','ON_ERROR_STOP=1','-qtA','-f','-'])
    return 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, UnicodeError) as exc:
        print(f'migrate: REFUSED: {format_exception(exc)}', file=sys.stderr)
        raise SystemExit(1)
    except OSError as exc:
        print(f'migrate: REFUSED: {format_oserror(exc)}', file=sys.stderr)
        raise SystemExit(1)
