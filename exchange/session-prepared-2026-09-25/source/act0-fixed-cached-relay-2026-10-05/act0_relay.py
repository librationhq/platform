"""Source-only ACT loopback transport. No launch is authorized by this module.
Fixed image/Perl/supplier/startup admission must be supplied and independently joined.
Failure retains actual handles; this module never signals or forcibly retires children.
"""
import hashlib
import os
import re
import selectors
import socket
import subprocess
import threading
import time
import uuid

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
QUEUE = 65536
STDERR_LIMIT = 4096


class RelayRefused(RuntimeError):
    pass


def qualify(admission, cfg, read_file):
    # These are external approved operation inputs, never discovered from a candidate.
    required = {'schema_version','status','image','platform','executable','suppliers',
                'container_env','child','queue_bytes','stderr_bytes','join_seconds'}
    if type(admission) is not dict or set(admission) != required:
        raise RelayRefused('RELAY_ADMISSION_SCHEMA')
    if type(admission['schema_version']) is not int or admission['schema_version'] != 1:
        raise RelayRefused('RELAY_ADMISSION_SCHEMA')
    if admission['status'] != 'APPROVED_SOURCE_AND_STARTUP':
        raise RelayRefused('RELAY_SUPPLIERS_UNQUALIFIED')
    if admission['image'] != IMAGE or cfg['image'] != IMAGE or admission['platform'] != 'linux/arm64':
        raise RelayRefused('RELAY_IMAGE')
    ex = admission['executable']
    if type(ex) is not dict or set(ex) != {'path','bytes','sha256'} or ex['path'] != '/usr/bin/perl':
        raise RelayRefused('RELAY_EXECUTABLE')
    if type(ex['bytes']) is not int or not 0 < ex['bytes'] <= 8388608 or re.fullmatch('[0-9a-f]{64}',ex['sha256']) is None:
        raise RelayRefused('RELAY_EXECUTABLE_PIN')
    rows = admission['suppliers']
    if type(rows) is not list or not rows or len({r['path'] for r in rows}) != len(rows):
        raise RelayRefused('RELAY_SUPPLIERS')
    for r in rows:
        if type(r) is not dict or set(r) != {'path','bytes','sha256','role'}:
            raise RelayRefused('RELAY_SUPPLIER_SCHEMA')
        if type(r['path']) is not str or not r['path'].startswith('/') or '..' in r['path'].split('/'):
            raise RelayRefused('RELAY_SUPPLIER_PATH')
        if type(r['bytes']) is not int or not 0 < r['bytes'] <= 1048576 or re.fullmatch('[0-9a-f]{64}',r['sha256']) is None:
            raise RelayRefused('RELAY_SUPPLIER_PIN')
    if sum(r['bytes'] for r in rows) > 16777216:
        raise RelayRefused('RELAY_SUPPLIER_BOUND')
    if not {'Socket','Fcntl','ELF_LOADER','STARTUP_CLOSURE'} <= {r['role'] for r in rows}:
        raise RelayRefused('RELAY_SUPPLIER_CLOSURE')
    env = admission['container_env']
    if type(env) is not list or any(type(v) is not str or '=' not in v or '\x00' in v for v in env):
        raise RelayRefused('RELAY_CONTAINER_ENV')
    names = [v.split('=',1)[0] for v in env]
    if len(set(names)) != len(names) or any(n.startswith(('PERL','LD_','DYLD_')) for n in names):
        raise RelayRefused('RELAY_STARTUP_HOOK')
    # Full Config.Env comparison is required in ACTOwner before any exec.
    if admission['queue_bytes'] != QUEUE or type(admission['queue_bytes']) is not int:
        raise RelayRefused('RELAY_QUEUE')
    if admission['stderr_bytes'] != STDERR_LIMIT or type(admission['stderr_bytes']) is not int:
        raise RelayRefused('RELAY_STDERR')
    j = admission['join_seconds']
    if type(j) not in (int,float) or not 0 < j < float('inf'):
        raise RelayRefused('RELAY_JOIN_BOUND')
    c = admission['child']
    if type(c) is not dict or set(c) != {'path','bytes','sha256'}:
        raise RelayRefused('RELAY_CHILD_REF')
    if type(c['path']) is not str or type(c['bytes']) is not int or not 0 < c['bytes'] <= 8192 or type(c['sha256']) is not str or re.fullmatch('[0-9a-f]{64}',c['sha256']) is None:
        raise RelayRefused('RELAY_CHILD_REF')
    raw = read_file(c['path'])
    if type(raw) is not bytes or len(raw) != c['bytes'] or hashlib.sha256(raw).hexdigest() != c['sha256']:
        raise RelayRefused('RELAY_CHILD_PIN')
    return raw.decode('ascii')


class Relay:
    def __init__(self, cfg, admission, program, container_id, generation):
        self.cfg, self.admission, self.program = cfg, admission, program
        self.container_id, self.generation = container_id, generation
        self.listener = None
        self.thread = None
        self.records = []
        self.quarantined = False
        self.original_error = None
        self._stop = threading.Event()
        self._lock = threading.RLock()
        self._pending_client = None
        self._terminal = False

    def is_exact_thread(self, t):
        return t is self.thread and t is not None

    def evidence(self):
        # Does not serialize wire data, environments or live handles.
        with self._lock:
            return {'generation':self.generation,'container_id':self.container_id,
                    'quarantined':self.quarantined,'terminal':self._terminal,
                    'thread_alive':self.thread is not None and self.thread.is_alive(),
                    'pending_accepted':self._pending_client is not None,
                    'children':[dict(correlation=r['corr'],generation=self.generation,
                       acquired=r['proc'] is not None,returncode=r['returncode'],
                       diagnostic_bytes=len(r['stderr']),diagnostic_sha256=hashlib.sha256(r['stderr']).hexdigest(),
                       hashes={k:r[k].hexdigest() for k in ('host_hash','input_hash','output_hash','client_hash')},
                       perl_pid=r.get('perl_pid'),acknowledged=r.get('ack',False),
                       host_read=r['host_read'],child_written=r['child_written'],
                       child_read=r['child_read'],host_written=r['host_written'],
                       retired=r.get('retired',False)) for r in self.records]}

    def start(self):
        with self._lock:
            if self.listener is not None or self.thread is not None or self.quarantined:
                raise RelayRefused('RELAY_NOT_REARMABLE')
            # This exclusive bind is the decisive host publication fact; no Docker -p.
            self.listener = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            try:
                self.listener.bind(('127.0.0.1',self.cfg['port']))
                self.listener.listen()
                self.listener.setblocking(False)
                self.thread = threading.Thread(target=self._run,name='act-owned-relay',daemon=False)
                self.thread.start()
            except BaseException as exc:
                self.original_error = exc
                self.quarantined = True
                if self.thread is None:
                    self.listener.close()
                raise

    def _acquire(self, client):
        corr = uuid.uuid4().hex
        r = dict(corr=corr,client=client,proc=None,returncode=None,
                 to_child=bytearray(),to_host=bytearray(),stderr=bytearray(),
                 host_eof=False,out_eof=False,err_eof=False,in_closed=False,
                 host_wr_closed=False,host_read=0,child_written=0,
                 child_read=0,host_written=0,ack=False,retired=False,
                 host_hash=hashlib.sha256(),input_hash=hashlib.sha256(),
                 output_hash=hashlib.sha256(),client_hash=hashlib.sha256())
        # Caller holds _lock and retains _pending_client before fallible preparation.
        # Transfer custody only after the complete record is registered.
        self.records.append(r)
        self._pending_client = None
        argv = [self.cfg['docker'],'--config',self.cfg['client_config_root'],
                '--host',self.cfg['docker_host'],'exec','-i',self.container_id,
                '/usr/bin/perl','-e',self.program,corr]
        r['argv'] = argv
        r['proc'] = subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE,env=dict(self.cfg['native_env']),
                     cwd=self.cfg['task_root'],close_fds=True)
        client.setblocking(False)
        for h in (r['proc'].stdin,r['proc'].stdout,r['proc'].stderr):
            os.set_blocking(h.fileno(),False)
        return r

    @staticmethod
    def _read(fd, count):
        try:
            return os.read(fd,count)
        except (BlockingIOError,InterruptedError):
            return None

    @staticmethod
    def _write(fd, buf, digest):
        try:
            n = os.write(fd,buf)
        except (BlockingIOError,InterruptedError):
            return 0
        if n <= 0:
            raise RelayRefused('RELAY_ZERO_WRITE')
        digest.update(buf[:n])
        del buf[:n]
        return n

    def _ack(self,r):
        p = r['proc']
        # START/END use the child's PID, not the Docker-client host PID.
        pattern = (rb'ACTRELAY1 START '+r['corr'].encode()+rb' ([1-9][0-9]*)\n'
                   rb'ACTRELAY1 END '+r['corr'].encode()+rb' ([1-9][0-9]*) '
                   rb'([0-9]+) ([0-9]+) ([0-9]+) ([0-9]+)\n')
        m = re.fullmatch(pattern,bytes(r['stderr']))
        if m is None or m[1] != m[2] or p.returncode != 0:
            raise RelayRefused('RELAY_CHILD_ACK')
        if tuple(map(int,m.groups()[2:])) != (
               r['host_read'],r['child_written'],r['child_read'],r['host_written']):
            raise RelayRefused('RELAY_BYTE_COUNTERS')
        if r['host_hash'].digest() != r['input_hash'].digest() or r['output_hash'].digest() != r['client_hash'].digest():
            raise RelayRefused('RELAY_BYTE_HASHES')
        r['perl_pid'] = int(m[1]); r['ack'] = True

    def _run(self):
        try:
            with selectors.DefaultSelector() as sel:
                while True:
                    with self._lock:
                        for key in list(sel.get_map().values()):
                            sel.unregister(key.fileobj)
                        if self._stop.is_set() and self.listener is not None:
                            self.listener.close(); self.listener = None
                        if self.listener is not None:
                            sel.register(self.listener,selectors.EVENT_READ,('accept',None))
                        for r in self.records:
                            if r['retired']:
                                continue
                            p = r['proc']
                            if p is None:
                                raise RelayRefused('RELAY_ACQUISITION_UNCERTAIN')
                            r['returncode'] = p.poll()  # poll reaps actual native child.
                            if r['returncode'] is not None and r['returncode'] != 0:
                                raise RelayRefused('RELAY_CHILD_NONZERO')
                            if r['host_eof'] and not r['to_child'] and not r['in_closed']:
                                p.stdin.close(); r['in_closed'] = True
                            if r['out_eof'] and not r['to_host'] and not r['host_wr_closed']:
                                r['client'].shutdown(socket.SHUT_WR); r['host_wr_closed']=True
                            if (r['host_eof'] and r['out_eof'] and r['err_eof'] and
                                not r['to_host'] and not r['to_child'] and p.returncode is not None):
                                self._ack(r)
                                for h in (p.stdin,p.stdout,p.stderr,r['client']):
                                    h.close()
                                r['retired'] = True
                                continue
                            events = 0
                            if not r['host_eof'] and len(r['to_child']) < QUEUE:
                                events |= selectors.EVENT_READ
                            if r['to_host']:
                                events |= selectors.EVENT_WRITE
                            if events:
                                sel.register(r['client'],events,('client',r))
                            if r['to_child'] and not r['in_closed']:
                                sel.register(p.stdin,selectors.EVENT_WRITE,('in',r))
                            if not r['out_eof'] and len(r['to_host']) < QUEUE:
                                sel.register(p.stdout,selectors.EVENT_READ,('out',r))
                            if not r['err_eof']:
                                sel.register(p.stderr,selectors.EVENT_READ,('err',r))
                        if self._stop.is_set() and all(r['retired'] for r in self.records):
                            self._terminal = True
                            return
                    for key,events in sel.select(0.05):
                        with self._lock:
                            kind,r = key.data
                            if kind == 'accept':
                                with self._lock:
                                    if self._stop.is_set():
                                        continue
                                    self._pending_client,_address = self.listener.accept()
                                    self._acquire(self._pending_client)
                                continue
                            if kind == 'client':
                                if events & selectors.EVENT_READ:
                                    part = self._read(key.fd,QUEUE-len(r['to_child']))
                                    if part == b'': r['host_eof'] = True
                                    elif part is not None:
                                        r['to_child'].extend(part); r['host_read'] += len(part); r['host_hash'].update(part)
                                if events & selectors.EVENT_WRITE:
                                    r['host_written'] += self._write(key.fd,r['to_host'],r['client_hash'])
                            elif kind == 'in':
                                r['child_written'] += self._write(key.fd,r['to_child'],r['input_hash'])
                            elif kind in ('out','err'):
                                cap = QUEUE-len(r['to_host']) if kind=='out' else STDERR_LIMIT+1-len(r['stderr'])
                                part = self._read(key.fd,cap)
                                if part == b'':
                                    r['out_eof' if kind=='out' else 'err_eof'] = True
                                elif part is not None:
                                    if kind=='out':
                                        r['to_host'].extend(part); r['child_read'] += len(part); r['output_hash'].update(part)
                                    else:
                                        r['stderr'].extend(part)
                                        if len(r['stderr']) > STDERR_LIMIT:
                                            raise RelayRefused('RELAY_STDERR_BOUND')
        except BaseException as exc:
            # Preserve handles/Popen/socket/queues; no cleanup or synthetic ACK.
            with self._lock:
                self.original_error = exc
                self.quarantined = True
            # Keep this exact non-daemon owner and Popen originals alive.
            # No socket closure, child signal, replacement launch or removal.
            while True:
                with self._lock:
                    uncertain = self._pending_client is not None or any(r['proc'] is None for r in self.records)
                    live = False
                    for r in self.records:
                        if r['proc'] is not None:
                            try:
                                r['returncode'] = r['proc'].poll()
                                live = live or r['returncode'] is None
                            except BaseException:
                                uncertain = True
                    if not uncertain and not live:
                        return
                time.sleep(0.05)

    def stop(self):
        with self._lock:
            if self.quarantined:
                raise RelayRefused('RELAY_QUARANTINED')
            self._stop.set()
            thread = self.thread
        # Join outside _lock so the exact worker can earn terminal state.
        if thread is not None:
            thread.join(self.admission['join_seconds'])
        with self._lock:
            if thread is not None and thread.is_alive():
                self.quarantined = True
                raise RelayRefused('RELAY_JOIN_UNCERTAIN')
            if (self.quarantined or self._pending_client is not None or not self._terminal or
                    any(not r['retired'] for r in self.records)):
                self.quarantined = True
                raise RelayRefused('RELAY_RETIREMENT_UNCERTAIN')
