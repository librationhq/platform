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
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import bootstrap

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


def script(migrations: list[Migration]) -> bytes:
    captured = bootstrap.from_sources(tuple(bootstrap.Source(m.name,m.version,m.source,m.sha)
                                            for m in migrations), ledger_mode='reconciled')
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


def main() -> int:
    if os.environ.get('RUN_GATED_MIGRATE') != 'I-AM-THE-GATED-RELEASE-STEP':
        raise ValueError('explicit gated release word is required')
    dsn = os.environ.get('SPINE_MIGRATE_DATABASE_URL')
    if not dsn: raise ValueError('SPINE_MIGRATE_DATABASE_URL is required')
    migrations = capture(Path(sys.argv[1]))
    payload = script(migrations)
    # Also bind psql's startup encoding; the ASCII-only SQL preamble explicitly
    # seats/checks it even when the connection DSN overrides startup defaults.
    os.environ['PGCLIENTENCODING'] = 'UTF8'
    print(f'migrate: captured {len(migrations)} migration files before connecting',flush=True)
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
