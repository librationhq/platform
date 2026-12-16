"""One closed pre0046 bridge shared by fixtures, full apply and release.

No DB driver, executor, plugin selection or authority grant. Capture before
connecting; original migration bytes/hashes remain separate from bootstrap.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
BRIDGE_PATH = ROOT / 'bootstrap/pre0046_ri_always_v1.sql'
_CODE_PATH = Path(__file__).resolve()
_PACKAGE_PATH = ROOT / '__init__.py'
_PREVERIFIED = (
    type(globals().get('_VERIFIED_CODE')) is bytes
    and type(globals().get('_VERIFIED_PACKAGE')) is bytes
)
_LOADED_CODE = globals()['_VERIFIED_CODE'] if _PREVERIFIED else _CODE_PATH.read_bytes()
_LOADED_PACKAGE = globals()['_VERIFIED_PACKAGE'] if _PREVERIFIED else _PACKAGE_PATH.read_bytes()
OPERATION = 'pre0046-ri-always/v1'
PLACEHOLDER = '(computed by the apply harness at apply time)'
_EXPECTED_45 = 'c720e0649de234edc54b414204212e1bf9d4594a87b92cc729208256ed30858a'
_REQUIRED = {'0046': ('0046_the_hardening_stops_naming_its_tables.sql', '277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa'), '0047': ('0047_the_hardening_stops_naming_its_schema.sql', '669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6')}


def _canonical_ledger_mode(ledger_mode):
    if type(ledger_mode) is not str:
        raise ValueError('unsupported ledger mode')
    if ledger_mode == 'placeholder':
        return 'placeholder'
    if ledger_mode == 'reconciled':
        return 'reconciled'
    raise ValueError('unsupported ledger mode')


def _snapshot_source(source):
    if type(source) is not Source:
        raise ValueError('source must be an exact Source instance')
    try:
        name = source.name
        version = source.version
        raw = source.source
        sha = source.sha
    except AttributeError as exc:
        raise ValueError('incomplete Source instance') from exc
    if (
        type(name) is not str
        or type(version) is not str
        or type(raw) is not bytes
        or type(sha) is not str
    ):
        raise ValueError('source fields must be exact str/bytes')
    return Source(name, version, raw, sha)


def corpus_digest(sources):
    if isinstance(sources, (str, bytes, bytearray)):
        raise ValueError('sources must be an iterable of Source')
    h = hashlib.sha256()
    for source in sources:
        snap = _snapshot_source(source)
        raw = snap.source
        h.update(b'\0' + snap.name.encode('UTF8') + b'\0')
        h.update(len(raw).to_bytes(8, 'big') + raw)
    return h.hexdigest()


def ledger45_expression():
    return "(SELECT pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(coalesce(pg_catalog.jsonb_agg(pg_catalog.to_jsonb(m) ORDER BY m.version)::text,'[]'),'UTF8')),'hex') FROM spine.schema_migrations m WHERE m.version<'0046')"


def ledger_guard(expected=None):
    if expected is not None:
        if type(expected) is not str or not re.fullmatch('[0-9a-f]{64}', expected):
            raise ValueError('invalid internal ledger receipt')
        value = "'" + expected + "'"
    else:
        value = '(SELECT prior45_sha FROM pg_temp.bootstrap_ri_receipt)'
    return ("DO $bootstrap_ledger$ BEGIN PERFORM pg_catalog.set_config('search_path','pg_catalog,pg_temp',true); "
            "PERFORM pg_catalog.set_config('TimeZone','UTC',true); PERFORM pg_catalog.set_config('DateStyle','ISO, YMD',true); IF (SELECT count(*) FROM spine.schema_migrations WHERE version<'0046')<>45 OR "
            + ledger45_expression() + ' IS DISTINCT FROM ' + value
            + " THEN RAISE EXCEPTION 'bootstrap_prior45_changed_across0046'; END IF; END $bootstrap_ledger$;\n").encode()


PRE47 = br"""BEGIN READ ONLY;
SET LOCAL search_path = pg_catalog, pg_temp;
DO $bootstrap_47$ BEGIN
 IF pg_catalog.current_setting('session_replication_role')<>'origin' THEN
 RAISE EXCEPTION 'bootstrap_pre0047_requires_origin'; END IF;
 IF EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\_%'
 AND n.nspname<>'information_schema' AND t.tgisinternal AND t.tgenabled<>'A'
 AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped)) THEN
 RAISE EXCEPTION 'bootstrap_pre0047_pending_unproved'; END IF;
END $bootstrap_47$;
COMMIT;
"""


@dataclass(frozen=True)
class Source:
    name: str
    version: str
    source: bytes
    sha: str


@dataclass(frozen=True)
class Bridge:
    identity: str
    source: bytes
    sha: str
    artifact_sha: str
    implementation_sha: str
    mode: str

    def checked_notice(self, stderr):
        """Retain only this bridge's checked-not-committed target record."""
        if type(stderr) is bytes:
            text = stderr.decode('UTF8')
        elif type(stderr) is str:
            text = stderr
        else:
            raise ValueError('bootstrap checked target record missing or ambiguous')
        records = [line[line.index('BOOTSTRAP_CHECKED:'):]
                   for line in text.splitlines() if 'BOOTSTRAP_CHECKED:' in line]
        if len(records) != 1:
            raise ValueError('bootstrap checked target record missing or ambiguous')
        record = json.loads(records[0].split(':', 1)[1])
        if (type(record) is not dict or record.get('identity') != self.identity
                or record.get('phase') != 'checked_not_committed'
                or type(record.get('targets')) is not list):
            raise ValueError('bootstrap checked target record differs')
        return records[0]

    def committed_receipt(self, stdout):
        if type(stdout) is bytes:
            lines = stdout.decode('UTF8').splitlines()
        elif type(stdout) is str:
            lines = stdout.splitlines()
        else:
            raise ValueError('bootstrap commit unacknowledged; reread boundary, never infer rollback')
        receipts = [json.loads(line.split(':', 1)[1]) for line in lines if line.startswith('BOOTSTRAP_COMMITTED:')]
        if len(receipts) != 1:
            raise ValueError('bootstrap commit unacknowledged; reread boundary, never infer rollback')
        receipt = receipts[0]
        fields = {'operation','identity','artifact_sha','implementation_sha','prefix_sha',
                  'mode','phase','database','actor','replication_role','caller_path',
                  'caller_timezone','targets','prior45_sha'}
        if (type(receipt) is not dict or set(receipt) != fields or receipt.get('identity') != self.identity
                or receipt.get('operation') != OPERATION or receipt.get('phase') != 'committed'
                or receipt.get('artifact_sha') != self.artifact_sha
                or receipt.get('implementation_sha') != self.implementation_sha
                or receipt.get('prefix_sha') != _EXPECTED_45 or receipt.get('mode') != self.mode
                or receipt.get('replication_role') != 'origin'
                or type(receipt.get('prior45_sha')) is not str
                or not re.fullmatch('[0-9a-f]{64}', receipt['prior45_sha'])
                or type(receipt.get('targets')) is not int or receipt['targets'] < 0):
            raise ValueError('bootstrap committed receipt differs from captured operation')
        return receipt


@dataclass(frozen=True)
class Capture:
    migrations: tuple[Source, ...]
    bridge: Bridge | None
    digest: str


def _check_loaded_code():
    if _PREVERIFIED:
        verified_code = globals().get('_VERIFIED_CODE')
        verified_pkg = globals().get('_VERIFIED_PACKAGE')
        if (
            type(_LOADED_CODE) is not bytes
            or type(_LOADED_PACKAGE) is not bytes
            or type(verified_code) is not bytes
            or type(verified_pkg) is not bytes
            or _LOADED_CODE != verified_code
            or _LOADED_PACKAGE != verified_pkg
        ):
            raise ValueError('bootstrap code changed; restart before capture')
    elif (
        type(_LOADED_CODE) is not bytes
        or type(_LOADED_PACKAGE) is not bytes
        or _CODE_PATH.read_bytes() != _LOADED_CODE
        or _PACKAGE_PATH.read_bytes() != _LOADED_PACKAGE
    ):
        raise ValueError('bootstrap code changed; restart before capture')


def capture(paths, *, ledger_mode):
    _check_loaded_code()
    mode = _canonical_ledger_mode(ledger_mode)
    if isinstance(paths, (str, bytes, bytearray)):
        raise ValueError('paths must be an iterable of paths')
    sources = []
    for path in paths:
        path = Path(path)
        data = path.read_bytes()
        sources.append(Source(path.name, path.name[:4], data, hashlib.sha256(data).hexdigest()))
    return from_sources(tuple(sources), ledger_mode=mode)


def from_sources(sources, *, ledger_mode, bridge_source=None, expected_bridge_sha=None):
    _check_loaded_code()
    mode = _canonical_ledger_mode(ledger_mode)
    if bridge_source is not None and type(bridge_source) is not bytes:
        raise ValueError('bridge_source must be bytes')
    if expected_bridge_sha is not None and (
        type(expected_bridge_sha) is not str or not re.fullmatch('[0-9a-f]{64}', expected_bridge_sha)
    ):
        raise ValueError('invalid expected bridge digest')
    if bridge_source is not None and expected_bridge_sha is not None:
        if hashlib.sha256(bridge_source).hexdigest() != expected_bridge_sha:
            raise ValueError('bridge artifact differs from expected digest')
    if isinstance(sources, (str, bytes, bytearray)):
        raise ValueError('sources must be an iterable of Source')
    frozen_sources = tuple(_snapshot_source(s) for s in sources)
    if any(s.sha != hashlib.sha256(s.source).hexdigest() or s.version != s.name[:4] for s in frozen_sources):
        raise ValueError('captured source identity differs')
    bridge = None
    if any(s.version >= '0046' for s in frozen_sources):
        if len(frozen_sources) < 46 or corpus_digest(frozen_sources[:45]) != _EXPECTED_45:
            raise ValueError('unsupported historical prefix for pre0046 bridge')
        for index in (45, 46):
            if index < len(frozen_sources):
                s = frozen_sources[index]
                if (s.name, s.sha) != _REQUIRED[f'{index+1:04d}']:
                    raise ValueError('unsupported historical prefix at0046/0047')
        if bridge_source is None:
            if _PREVERIFIED:
                raise ValueError('preverified bootstrap requires verified bridge_source bytes')
            artifact = BRIDGE_PATH.read_bytes()
        else:
            artifact = bridge_source
        if type(artifact) is not bytes:
            raise ValueError('bridge_source must be bytes')
        code_sha = hashlib.sha256(_LOADED_CODE + b'\0' + _LOADED_PACKAGE).hexdigest()
        artifact_sha = hashlib.sha256(artifact).hexdigest()
        if expected_bridge_sha is not None and artifact_sha != expected_bridge_sha:
            raise ValueError('bridge artifact differs from expected digest')
        identity = hashlib.sha256((OPERATION + code_sha + artifact_sha + _EXPECTED_45 + mode).encode()).hexdigest()
        pieces = frozen_sources[34].source.decode('UTF8').split('$$')
        if len(pieces) != 5:
            raise ValueError('unsupported original0035 bodies')
        expected = [(s.version, PLACEHOLDER if mode == 'placeholder' else s.sha) for s in frozen_sources[:45]]
        literals = {
            '@@IDENTITY@@': identity, '@@CODE_SHA@@': code_sha,
            '@@ARTIFACT_SHA@@': artifact_sha, '@@PREFIX_SHA@@': _EXPECTED_45,
            '@@MODE@@': mode,
            '@@HARDENER@@': pieces[1].replace("'", "''"),
            '@@WRAPPER@@': pieces[3].replace("'", "''"),
            '@@LEDGER@@': json.dumps(expected).replace("'", "''"),
            '@@LEDGER45_EXPRESSION@@': ledger45_expression(),
        }
        sql = artifact.decode('UTF8')
        for key, value in literals.items():
            sql = sql.replace(key, value)
        if '@@' in sql:
            raise ValueError('unresolved bridge token')
        data = sql.encode('UTF8')
        bridge = Bridge(identity, data, hashlib.sha256(data).hexdigest(), artifact_sha, code_sha, mode)
    digest = hashlib.sha256((corpus_digest(frozen_sources) + hashlib.sha256(_LOADED_CODE + b'\0' + _LOADED_PACKAGE).hexdigest()
                             + (bridge.identity if bridge else 'no-bridge')).encode()).hexdigest()
    return Capture(frozen_sources, bridge, digest)
