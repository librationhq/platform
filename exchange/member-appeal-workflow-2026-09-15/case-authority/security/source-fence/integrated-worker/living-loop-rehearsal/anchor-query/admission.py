"""Finite audit admission for the unchanged anchor.make_query; no callable replacement."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile


class QueryAdmission:
    def __init__(self, manifest_path, manifest_sha, output):
        data = Path(manifest_path).read_bytes()
        if hashlib.sha256(data).hexdigest() != manifest_sha:
            raise RuntimeError('Anchor-query manifest changed.')
        self.spec = json.loads(data)
        self.anchor = None
        self.created = set()
        self.calls = []
        self.refusals = []
        self.run = subprocess.run
        self.popen = subprocess.Popen
        self.mkdtemp = tempfile.mkdtemp
        self.temporary_directory = tempfile.TemporaryDirectory
        self._verify_files()
        self._reject_ambient_configuration()
        output = Path(output)
        if not output.is_absolute() or output.is_symlink() or not output.is_dir():
            self._refuse('The query output owner is unavailable.')
        self.empty_modules = output / 'openssl-empty-modules'
        self.empty_modules.mkdir(mode=0o700)
        self.environment = {
            'PATH': str(Path(self.spec['executable']).parent),
            'OPENSSL_CONF': self.spec['configuration'],
            'OPENSSL_MODULES': str(self.empty_modules),
            'OPENSSL_ENGINES': str(self.empty_modules),
        }
        os.environ.update(self.environment)

    def _refuse(self, reason):
        self.refusals.append(reason)
        raise RuntimeError(reason)

    def _verify_files(self):
        for item in self.spec['files']:
            path = Path(item['path'])
            if (str(path.resolve()) != item['path'] or not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']):
                self._refuse('A bound anchor-query file changed.')

    def _reject_ambient_configuration(self):
        allowed = {'OPENSSL_CONF', 'OPENSSL_MODULES', 'OPENSSL_ENGINES'} if hasattr(self, 'environment') else set()
        if any(key.startswith(('DYLD_', 'LD_')) or key == 'RANDFILE'
               or (key.startswith('OPENSSL_') and key not in allowed) for key in os.environ):
            self._refuse('Ambient native or OpenSSL configuration is outside this query.')

    def _verify_environment(self):
        self._reject_ambient_configuration()
        if any(os.environ.get(k) != v for k, v in self.environment.items()):
            self._refuse('The exact query environment changed.')
        if self.empty_modules.is_symlink() or not self.empty_modules.is_dir() or any(self.empty_modules.iterdir()):
            self._refuse('The empty provider and engine directory changed.')

    def bind_anchor(self, anchor):
        if (self.anchor is not None or anchor.__name__ != 'packages.spine.store.anchor'
                or anchor.__file__ != self.spec['anchor_source']
                or anchor.make_query.__code__.co_filename != self.spec['anchor_source']
                or anchor._TIMEOUT != 30 or anchor.subprocess is not subprocess
                or anchor.tempfile is not tempfile or anchor.os is not os):
            self._refuse('The real selected anchor does not match the query binding.')
        self._verify_files()
        self.anchor = anchor
        self.query = anchor.make_query

    def _anchor_frame(self):
        frame = sys._getframe(1)
        while frame is not None:
            if self.anchor is not None and frame.f_code is self.query.__code__:
                return frame
            frame = frame.f_back
        return None

    def observe_mkdtemp(self, args):
        frame = self._anchor_frame()
        if frame is None:
            return
        path = Path(args[0])
        digest = frame.f_locals.get('digest')
        if (type(digest) is not bytes or len(digest) != 32
                or tempfile.mkdtemp is not self.mkdtemp
                or tempfile.TemporaryDirectory is not self.temporary_directory
                or not path.is_absolute() or path.parent.resolve() != Path(tempfile.gettempdir()).resolve()
                or os.path.lexists(path)):
            self._refuse('The query temporary-directory creation is not the selected operation.')
        self.created.add(str(path))

    def admit_popen(self, args):
        frame = self._anchor_frame()
        if frame is None:
            self._refuse('Only the selected anchor timestamp-query process may launch.')
        run_frame = sys._getframe(1)
        while run_frame is not None and run_frame.f_code is not self.run.__code__:
            run_frame = run_frame.f_back
        if (run_frame is None or run_frame.f_back is not frame
                or subprocess.run is not self.run or subprocess.Popen is not self.popen
                or self.anchor.make_query is not self.query):
            self._refuse('The query must use the unchanged real subprocess.run caller.')
        local = run_frame.f_locals
        if (local.get('check') is not True or local.get('capture_output') is not True
                or local.get('timeout') != 30 or local.get('input') is not None
                or local.get('kwargs') != {'stdout': subprocess.PIPE, 'stderr': subprocess.PIPE}):
            self._refuse('The real query subprocess options differ from the reviewed call.')
        digest, directory, qpath = (frame.f_locals.get(k) for k in ('digest', 'd', 'qpath'))
        if type(digest) is not bytes or len(digest) != 32 or type(directory) is not str:
            self._refuse('The query digest or directory is unavailable.')
        expected = ['openssl', 'ts', '-query', '-digest', digest.hex(), '-sha256', '-cert', '-out', qpath]
        if (len(args) != 4 or args[0] != 'openssl' or args[1] != expected
                or args[2] is not None or args[3] is not None
                or qpath != os.path.join(directory, 'req.tsq')
                or directory not in self.created or os.path.lexists(qpath)
                or len(self.calls) >= self.spec['expected_query_count']
                or any(call['directory'] == directory for call in self.calls)):
            self._refuse('The query command or owned output differs from the exact allowance.')
        metadata = os.lstat(directory)
        if (not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != os.getuid()
                or stat.S_IMODE(metadata.st_mode) != 0o700):
            self._refuse('The query temporary directory is not private and owned.')
        self._verify_environment()
        self._verify_files()
        self.calls.append({'executable': self.spec['executable'], 'argv': expected,
                           'directory': directory, 'timeout_seconds': 30,
                           'caller': self.spec['anchor_source'] + ':make_query'})

    def finish(self):
        drift_error = None
        try:
            self._verify_environment()
            self._verify_files()
        except Exception as exc:
            drift_error = type(exc).__name__
        remaining = sorted(path for path in self.created if os.path.lexists(path))
        return {'passed': bool(not self.refusals and drift_error is None and not remaining
                              and len(self.calls) == self.spec['expected_query_count']),
                'admitted_queries': self.calls, 'query_count': len(self.calls),
                'observed_temporary_directories': sorted(self.created),
                'remaining_temporary_directories': remaining,
                'refusals': self.refusals, 'final_input_error': drift_error,
                'scope': 'Exact local request generation; no TSA signing, token verification, PID or output-size claim.'}
