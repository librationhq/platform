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

from dataclasses import dataclass
import errno
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import NamedTuple

PLACEHOLDER = '(computed by the apply harness at apply time)'
# Stable, database-local, two-int advisory key; every release uses this key.
LOCK = '1279873618, 1296648018'
# Outside reviewed routine bodies, these controls belong to the runner.
PARSING_CONTROLS = {b'STANDARD_CONFORMING_STRINGS', b'CLIENT_ENCODING',
                    b'BACKSLASH_QUOTE', b'SET_CONFIG'}


@dataclass(frozen=True)
class Migration:
    name: str
    version: str
    source: bytes
    sha: str
    commit_start: int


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


def capture(directory: Path) -> list[Migration]:
    paths = sorted(directory.glob('*.sql'))
    if not paths: raise ValueError('no migration files')
    versions = []
    for path in paths:
        if not re.fullmatch(r'[0-9]{4}_[a-z0-9_]+\.sql', path.name):
            raise ValueError(f'unsupported migration filename: {path.name}')
        versions.append(path.name[:4])
    if len(set(versions)) != len(versions): raise ValueError('duplicate migration version')
    if versions != [f'{i:04d}' for i in range(1,len(paths)+1)]:
        raise ValueError('migration versions must be contiguous from 0001')
    result = []
    for path, version in zip(paths, versions):
        source = path.read_bytes()  # Exactly one read; execution never reopens it.
        parts = list(statements(source))
        if len(parts) < 3 or parts[0][2] != [b'BEGIN'] or parts[-1][2] != [b'COMMIT']:
            raise ValueError(f'{path.name}: expected one BEGIN; ... COMMIT; envelope')
        for _, _, tokens in parts[1:-1]:
            # The complete historical corpus has precisely this top-level SET
            # form (0001 and 0092). RESET/DISCARD could restore hostile defaults
            # without spelling any of the parsing controls above.
            tenant_local = [b'SET', b'LOCAL', b'APP', b'.', b'TENANT_ID', b'=', b'LITERAL']
            if (tokens[0] in {b'RESET', b'DISCARD'} or
                (tokens[0] == b'SET' and tokens != tenant_local)):
                raise ValueError(f'{path.name}: only SET LOCAL app.tenant_id = literal is supported')
            if tokens[0] in {b'BEGIN',b'START',b'COMMIT',b'END',b'ABORT',b'ROLLBACK',
                             b'SAVEPOINT',b'RELEASE',b'PREPARE'}:
                raise ValueError(f'{path.name}: internal transaction control is unsupported')
            if b'BEGIN' in tokens or b'ATOMIC' in tokens:
                raise ValueError(f'{path.name}: unquoted routine body is unsupported')
        result.append(Migration(path.name,version,source,hashlib.sha256(source).hexdigest(),parts[-1][0]))
    return result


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


class CheckedRelease(NamedTuple):
    version: str
    sha: str
    migrations: list[Migration]
    files: dict[str, bytes]
    digests: dict[str, str]


class _VerifiedBytesLoader(importlib.abc.Loader):
    """Execute only verified in-memory bytes from check_release(), never reopening disk for code."""

    def __init__(self, source: bytes, filename: str):
        self._source = source
        self._filename = filename

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        exec(compile(self._source, self._filename, 'exec', dont_inherit=True), module.__dict__)


class _VerifiedBundleFinder(importlib.abc.MetaPathFinder):
    """Serve only verified db and db.bootstrap modules from memory; refuse any other db.* import."""

    def __init__(self, root: Path, files: dict[str, bytes]):
        self._root = root
        self._files = files

    def find_spec(self, fullname, path, target=None):
        if fullname == 'db':
            origin = str(self._root / 'db/__init__.py')
            spec = importlib.util.spec_from_loader(
                fullname,
                _VerifiedBytesLoader(self._files['db/__init__.py'], origin),
                origin=origin,
                is_package=True,
            )
            spec.has_location = True
            spec.submodule_search_locations = [str(self._root / 'db')]
            return spec
        if fullname == 'db.bootstrap':
            origin = str(self._root / 'db/bootstrap.py')
            spec = importlib.util.spec_from_loader(
                fullname,
                _VerifiedBytesLoader(self._files['db/bootstrap.py'], origin),
                origin=origin,
                is_package=False,
            )
            spec.has_location = True
            return spec
        if fullname.startswith('db.'):
            raise ImportError(f'unlisted bundle module {shown(fullname)}')
        return None


def _bootstrap(root: Path | None = None, bundle: CheckedRelease | None = None):
    """db.bootstrap, imported at first use: in a bundled run only from check_release()'s verified bytes."""
    root_path = (root or Path(__file__).resolve().parents[1]).resolve()
    if bundle is None:
        root_str = str(root_path)
        if sys.path[:1] != [root_str]:
            sys.path.insert(0, root_str)
        from db import bootstrap
        return bootstrap
    for name in [k for k in sys.modules if k == 'db' or k.startswith('db.')]:
        del sys.modules[name]
    finder = _VerifiedBundleFinder(root_path, bundle.files)
    sys.meta_path.insert(0, finder)
    try:
        from db import bootstrap
    except OSError:
        raise ValueError('bundle file db/bootstrap.py or db/__init__.py cannot be read') from None
    finally:
        if finder in sys.meta_path:
            sys.meta_path.remove(finder)
    if getattr(bootstrap, '_LOADED_PACKAGE', None) != bundle.files['db/__init__.py']:
        raise ValueError('bundle file db/__init__.py differs from its manifest digest')
    if getattr(bootstrap, '_LOADED_CODE', None) != bundle.files['db/bootstrap.py']:
        raise ValueError('bundle file db/bootstrap.py differs from its manifest digest')
    return bootstrap


def script(migrations: list[Migration], *, bundle: CheckedRelease | None = None,
           root: Path | None = None) -> bytes:
    bootstrap = _bootstrap(root, bundle)
    try:
        captured = bootstrap.from_sources(
            tuple(bootstrap.Source(m.name, m.version, m.source, m.sha) for m in migrations),
            ledger_mode='reconciled',
        )
    except OSError:
        if bundle is not None:
            raise ValueError('bundle bootstrap file cannot be read') from None
        raise
    if bundle is not None and captured.bridge is not None:
        expected_bridge_sha = bundle.digests['db/bootstrap/pre0046_ri_always_v1.sql']
        expected_code_sha = hashlib.sha256(
            bundle.files['db/bootstrap.py'] + b'\0' + bundle.files['db/__init__.py']
        ).hexdigest()
        if captured.bridge.artifact_sha != expected_bridge_sha:
            raise ValueError('bundle file db/bootstrap/pre0046_ri_always_v1.sql differs from its manifest digest')
        if captured.bridge.implementation_sha != expected_code_sha:
            raise ValueError('bundle file db/bootstrap.py differs from its manifest digest')
        if hashlib.sha256(captured.bridge.source).hexdigest() != captured.bridge.sha:
            raise ValueError('bundle file db/bootstrap/pre0046_ri_always_v1.sql differs from its manifest digest')
    count = len(migrations)
    rows = ',\n'.join(f"({i},'{m.version}','{m.sha}')" for i,m in enumerate(migrations,1))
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
CREATE TEMP TABLE release_manifest (ordinal int PRIMARY KEY, version text UNIQUE NOT NULL, sha text NOT NULL);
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
    for i,m in enumerate(migrations,1):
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


def shown(text: str) -> str:
    """Text a bundle, a source tree or the environment chose, safe to print. Printable ASCII is printed as it is;
    anything else as bash's $'...' with C escapes and octal bytes (the escapes `ls -b` prints), so a name cannot
    move the cursor, erase a line or print a line of its own on the operator's terminal."""
    if text.isascii() and text.isprintable():
        return text
    escapes = {'\\': '\\\\', "'": "\\'", '\a': '\\a', '\b': '\\b', '\t': '\\t', '\n': '\\n',
               '\v': '\\v', '\f': '\\f', '\r': '\\r'}
    out = []
    for ch in text:
        if ch in escapes:
            out.append(escapes[ch])
        elif ' ' <= ch <= '~':
            out.append(ch)
        else:  # A file name's undecodable byte arrives as a surrogate escape: print the byte itself.
            out.extend(f'\\{b:03o}' for b in ch.encode('utf-8', 'surrogateescape' if '\udc80' <= ch <= '\udcff'
                                                       else 'surrogatepass'))
    return "$'" + ''.join(out) + "'"


def manifest_bytes(version, files, migrations) -> bytes:
    obj = {'format': BUNDLE_FORMAT, 'version': version, 'files': files, 'migrations': migrations}
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True) + '\n').encode('ascii')


def _read(root: Path, rel: str) -> bytes:
    """One read of a bundle file, never through a final link; a refusal names the bundle-relative path."""
    try:
        fd = os.open(root / rel, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as stream:
            return stream.read()
    except FileNotFoundError:
        raise ValueError(f'bundle file {shown(rel)} is missing') from None
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError(f'bundle path {shown(rel)} is a link') from None
        raise ValueError(f'bundle file {shown(rel)} cannot be read') from None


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


def check_release(root: Path, named, migrations_dir: Path) -> CheckedRelease:
    """Refuse, before anything connects, a bundle that is not exactly the named release.

    -> CheckedRelease(version, manifest sha256, captured corpus, verified bundle file bytes, manifest file digests).
    main() calls it before psql starts.
    """
    if named is None:
        raise ValueError('a release bundle is present; name it in RELEASE_BUNDLE as <version>@<manifest sha256>')
    if not os.path.lexists(root / MANIFEST):
        raise ValueError('RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root')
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
    files, digests = {}, {}
    for rel, digest in obj['files']:
        body = _read(root, rel)
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(f'bundle file {shown(rel)} differs from its manifest digest')
        files[rel] = body
        digests[rel] = digest
    if Path(migrations_dir).resolve() != (root / 'db/migrations').resolve():
        raise ValueError("MIGRATIONS_DIR is not the bundle's own corpus")
    for _, name, digest in obj['migrations']:  # Before capture() lexes them: an edit is named, whatever it breaks.
        if hashlib.sha256(_read(root, 'db/migrations/' + name)).hexdigest() != digest:
            raise ValueError(f'bundle migrations differ from the manifest (changed: {shown(name)})')
    try:
        captured = capture(root / 'db/migrations')
    except (ValueError, OSError, UnicodeError) as exc:  # Reached only if the corpus changes after the walk.
        raise ValueError(shown(str(exc))) from None
    listed = {m[0]: (m[1], m[2]) for m in obj['migrations']}
    read = {m.version: (m.name, m.sha) for m in captured}
    differ = [(word, sorted(names)) for word, names in (
        ('missing', [listed[v][0] for v in listed if v not in read]),
        ('extra', [read[v][0] for v in read if v not in listed]),
        ('changed', [read[v][0] for v in read if v in listed and read[v] != listed[v]])) if names]
    if differ:
        raise ValueError('bundle migrations differ from the manifest ('
                         + '; '.join(f"{word}: {', '.join(map(shown, names))}" for word, names in differ) + ')')
    return CheckedRelease(version, sha, captured, files, digests)


def _refuse_if_inside_bundle(migrations_dir: Path) -> None:
    """Refuse an unbundled run whose MIGRATIONS_DIR sits inside a tree carrying RELEASE_MANIFEST.json."""
    lexical = Path(os.path.abspath(migrations_dir))
    try:
        resolved = Path(migrations_dir).resolve()
    except RuntimeError:
        raise ValueError('MIGRATIONS_DIR cannot be resolved') from None
    seen = set()
    for base in (lexical, resolved):
        for ancestor in (base, *base.parents):
            if ancestor in seen:
                continue
            seen.add(ancestor)
            if os.path.lexists(ancestor / MANIFEST):
                raise ValueError(
                    'MIGRATIONS_DIR lies inside a release bundle (RELEASE_MANIFEST.json present); '
                    "run that bundle's own infra/migrate.sh with RELEASE_BUNDLE=<version>@<manifest sha256>"
                )


def main() -> int:
    if os.environ.get('RUN_GATED_MIGRATE') != 'I-AM-THE-GATED-RELEASE-STEP':
        raise ValueError('explicit gated release word is required')
    dsn = os.environ.get('SPINE_MIGRATE_DATABASE_URL')
    if not dsn: raise ValueError('SPINE_MIGRATE_DATABASE_URL is required')
    root = Path(__file__).resolve().parents[1]
    named = os.environ.get('RELEASE_BUNDLE')
    migrations_dir = Path(sys.argv[1])
    bundle = None
    if named is not None or os.path.lexists(root / MANIFEST):
        bundle = check_release(root, named, migrations_dir)
        migrations = bundle.migrations
    else:
        _refuse_if_inside_bundle(migrations_dir)
        migrations = capture(migrations_dir)
    payload = script(migrations, bundle=bundle, root=root)
    # Also bind psql's startup encoding; the ASCII-only SQL preamble explicitly
    # seats/checks it even when the connection DSN overrides startup defaults.
    os.environ['PGCLIENTENCODING'] = 'UTF8'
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
        os.execvp('psql',['psql',dsn,'-X','-w','-v','ON_ERROR_STOP=1','-qtA','-f','-'])
    return 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, UnicodeError) as exc:
        print(f'migrate: REFUSED: {exc}',file=sys.stderr)
        raise SystemExit(1)
